from decimal import Decimal

from django.db import models, transaction
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.utils import timezone

from VehiculesApp.models import CAPACITE_MAX_PAR_TYPE


class Offre(models.Model):
    prix = models.DecimalField(
        max_digits=10, decimal_places=2,
        validators=[MinValueValidator(Decimal('0.01'), "Le prix doit être supérieur à 0.")],
    )
    delai_jours = models.PositiveIntegerField(
        validators=[MinValueValidator(1, "Le délai doit être d'au moins 1 jour.")]
    )
    statut = models.CharField(max_length=20, choices=[
        ('proposee', 'Proposée'),
        ('acceptee', 'Acceptée'),
        ('refusee', 'Refusée'),
        ('retiree', 'Retirée'),
    ], default='proposee')
    date_proposition = models.DateField(auto_now_add=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    expedition = models.ForeignKey('ExpeditionsApp.Expedition', on_delete=models.CASCADE, related_name='offres')
    transporteur = models.ForeignKey('EntreprisesApp.Entreprise', on_delete=models.CASCADE, related_name='offres')
    vehicule = models.ForeignKey('VehiculesApp.Vehicule', on_delete=models.PROTECT, related_name='offres')

    class Meta:
        constraints = [
            # Règle 4 garantie aussi au niveau base de données
            models.UniqueConstraint(
                fields=['expedition', 'transporteur'],
                condition=models.Q(statut='proposee'),
                name='unique_offre_proposee_par_transporteur_et_expedition',
            ),
        ]

    def _ancien_statut(self):
        if self._state.adding or not self.pk:
            return None
        return Offre.objects.filter(pk=self.pk).values_list('statut', flat=True).first()

    def clean(self):
        super().clean()
        errors = {}
        nouvelle = self._state.adding
        ancien = self._ancien_statut()
        devient_acceptee = self.statut == 'acceptee' and ancien != 'acceptee'

        # Règle 1 : transporteur uniquement
        if self.transporteur_id and self.transporteur.type_entreprise != 'transporteur':
            errors['transporteur'] = "Une offre ne peut être créée que par une entreprise de type transporteur"

        # Règle 2 : le véhicule appartient au transporteur de l'offre
        if self.vehicule_id and self.transporteur_id and self.vehicule.entreprise_id != self.transporteur_id:
            errors['vehicule'] = "Le véhicule doit appartenir au transporteur de l'offre"

        # Règle 3 : l'expédition doit être publiée pour recevoir une nouvelle offre (ou accepter une offre)
        if self.expedition_id and (nouvelle or devient_acceptee) and self.expedition.statut != 'publiee':
            errors['expedition'] = "Cette expédition n'accepte plus d'offres (statut différent de « publiée »)"

        # Règle 4 : pas deux offres « proposee » du même transporteur sur la même expédition
        if self.statut == 'proposee' and self.expedition_id and self.transporteur_id:
            doublon = (Offre.objects
                       .filter(expedition_id=self.expedition_id,
                               transporteur_id=self.transporteur_id,
                               statut='proposee')
                       .exclude(pk=self.pk))
            if doublon.exists():
                errors['transporteur'] = "Ce transporteur a déjà une offre proposée active sur cette expédition"

        if self.vehicule_id:
            # Règle 6 : véhicule indisponible refusé sur une nouvelle offre
            if nouvelle and not self.vehicule.disponible:
                errors['vehicule'] = "Ce véhicule n'est pas disponible"

            # Règle 7 : compatibilité type de véhicule / poids de l'expédition
            if self.expedition_id:
                poids = self.expedition.poids_kg
                max_type = CAPACITE_MAX_PAR_TYPE.get(self.vehicule.type_vehicule)
                if max_type is not None and poids > max_type:
                    errors['vehicule'] = (
                        f"Un véhicule de type « {self.vehicule.get_type_vehicule_display()} » "
                        f"ne peut pas transporter plus de {max_type} kg"
                    )
                elif poids > self.vehicule.capacite_kg:
                    errors['vehicule'] = (
                        f"La capacité du véhicule ({self.vehicule.capacite_kg} kg) "
                        f"est inférieure au poids de l'expédition ({poids} kg)"
                    )

        if errors:
            raise ValidationError(errors)

    def save(self, *args, **kwargs):
        with transaction.atomic():
            ancien = self._ancien_statut()
            self.full_clean()
            super().save(*args, **kwargs)

            # Règle 5 : cascade à l'acceptation
            if self.statut == 'acceptee' and ancien != 'acceptee':
                maintenant = timezone.now()
                type(self.expedition).objects.filter(pk=self.expedition_id).update(
                    statut='attribuee', updated_at=maintenant)
                Offre.objects.filter(expedition_id=self.expedition_id, statut='proposee') \
                    .exclude(pk=self.pk) \
                    .update(statut='refusee', updated_at=maintenant)
                self.expedition.statut = 'attribuee'

    def __str__(self):
        return f"Offre #{self.pk} — {self.expedition} ({self.get_statut_display()})"