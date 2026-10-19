import re
from django.db import models, transaction
from django.utils import timezone
from django.contrib.auth.models import AbstractUser
from django.core.validators import MinLengthValidator, RegexValidator
from django.core.exceptions import ValidationError

def validate_email(value):
    if not value:
        raise ValidationError("Ladresse email est obligatoire")
    if not value.lower().endswith('@gmail.com'):
        raise ValidationError("Domaine invalid")


# Create your models here.
class Utilisateur(AbstractUser):
    user_id = models.CharField(max_length=8, primary_key=True, editable=False, validators=[RegexValidator(regex=r'^\d{2}user\d{2}$', message="Le id doit respecter le format AAuserNN (ex. 26user00).")])
    email = models.EmailField(unique=True, validators=[validate_email])
    telephone = models.CharField(max_length=15, null=True, blank=True)
    role = models.CharField(max_length=100, choices=[('chargeur', 'Chargeur'), ('transporteur', 'Transporteur'), ('administrateur', 'Administrateur')] , default='chargeur')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    @classmethod
    def _generate_user_id(cls):
        # Format AAuserNN : AA = 2 derniers chiffres de l'annee, NN = compteur 00-99 remis a zero chaque annee
        annee = timezone.now().strftime('%y')
        prefixe = f"{annee}user"
        dernier = cls.objects.filter(user_id__startswith=prefixe).order_by('-user_id').first()
        compteur = int(dernier.user_id[-2:]) + 1 if dernier else 0
        if compteur > 99:
            raise ValidationError(f"Limite de 100 inscriptions atteinte pour 20{annee}.")
        return f"{prefixe}{compteur:02d}"

    def save(self, *args, **kwargs):
        # save() s'execute a chaque sauvegarde : on ne genere l'id qu'a la creation
        with transaction.atomic():
            if not self.user_id:
                self.user_id = self._generate_user_id()
            self.full_clean()
            super().save(*args, **kwargs)


matricule_fiscal_validator= RegexValidator(regex=r'^\d{7}[/ -]?[A-Za-z][/ -]?[ABDNPEabdnpe][/ -]?[MPCNEmpcne][/ -]?\d{3}$', message="Format non conforme")



class Entreprise(models.Model):
    raison_sociale = models.CharField(max_length=200, null=False, blank=False)
    matricule_fiscal = models.CharField(max_length=17, null=False, blank=False, unique=True, validators=[matricule_fiscal_validator])
    adresse = models.TextField(validators=[MinLengthValidator(20, "Ladresse doit contenir au moins 20 caracteres")])
    type_entreprise = models.CharField(max_length=100, choices=[('chargeur', 'Chargeur'), ('transporteur', 'Transporteur')])
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    
    gerant = models.OneToOneField(Utilisateur, on_delete=models.CASCADE, related_name='entreprise')

    def __str__(self):
        return self.raison_sociale

    def clean(self):
        super().clean()
        # forme canonique : 13 caracteres majuscules sans separateurs (evite les doublons d'ecriture)
        if self.matricule_fiscal:
            self.matricule_fiscal = re.sub(r'[/ -]', '', self.matricule_fiscal).upper()

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)