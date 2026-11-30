from decimal import Decimal

from django.db import models, transaction
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.utils import timezone


def generate_reference():
    """Format EXP-AA-NNNNN : compteur 00001-99999 remis à zéro chaque année."""
    annee = timezone.now().strftime('%y')
    prefix = f"EXP-{annee}-"
    dernier = (Expedition.objects
               .filter(reference__startswith=prefix)
               .order_by('-reference')
               .first())
    compteur = int(dernier.reference[-5:]) + 1 if dernier else 1
    if compteur > 99999:
        raise ValidationError("Limite d'expéditions annuelle dépassée")
    return f"{prefix}{compteur:05d}"


class Expedition(models.Model):
    reference = models.CharField(max_length=20, unique=True, editable=False, blank=True)
    ville_depart = models.CharField(max_length=100)
    ville_arrivee = models.CharField(max_length=100)
    poids_kg = models.DecimalField(
        max_digits=10, decimal_places=2,
        validators=[MinValueValidator(Decimal('0.01'), "Le poids doit être supérieur à 0 kg.")],
    )
    date_souhaitee = models.DateField()
    description = models.TextField(blank=True)
    statut = models.CharField(
        max_length=20,
        choices=[
            ('publiee', 'Publiée'),
            ('attribuee', 'Attribuée'),
            ('en_cours', 'En cours'),
            ('livree', 'Livrée'),
            ('annulee', 'Annulée'),
        ],
        default='publiee',
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    entreprise = models.ForeignKey(
        'EntreprisesApp.Entreprise',
        on_delete=models.CASCADE,
        related_name='expeditions',
    )

    def clean(self):
        super().clean()
        if self.entreprise_id and self.entreprise.type_entreprise != 'chargeur':
            raise ValidationError({
                'entreprise': "Une expédition ne peut être créée que par une entreprise de type chargeur"
            })

    def save(self, *args, **kwargs):
        with transaction.atomic():
            if not self.reference:
                self.reference = generate_reference()
            self.full_clean()
            super().save(*args, **kwargs)

    def __str__(self):
        return self.reference