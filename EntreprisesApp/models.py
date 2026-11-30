from django.db import models, transaction
from django.contrib.auth.models import AbstractUser
from django.core.validators import MinLengthValidator, RegexValidator
from django.utils import timezone
from django.core.exceptions import ValidationError

def validate_email(value):
    if not value:
        raise ValidationError("L'adresse email est obligatoire")
    if not value.lower().endswith('@gmail.com'):
        raise ValidationError("Domaine invalide : seuls les emails @gmail.com sont acceptés")


def generate_user_id():
    """Format AAuserNN : AA = 2 derniers chiffres de l'année, NN = compteur 00-99 remis à zéro chaque année."""
    annee = timezone.now().strftime('%y')
    prefix = f"{annee}user"
    dernier = (Utilisateur.objects
               .filter(user_id__startswith=prefix)
               .order_by('-user_id')
               .first())
    compteur = int(dernier.user_id[-2:]) + 1 if dernier else 0
    if compteur > 99:
        raise ValidationError("Limite de 100 utilisateurs par an atteinte")
    return f"{prefix}{compteur:02d}"


class Utilisateur(AbstractUser):
    user_id = models.CharField(max_length=8, primary_key=True, editable=False)
    email = models.EmailField(unique=True, validators=[validate_email])
    telephone = models.CharField(max_length=15, null=True, blank=True)
    role = models.CharField(max_length=20, choices=[
        ('chargeur', 'Chargeur'),
        ('transporteur', 'Transporteur'),
        ('admin', 'Administrateur'),
    ], default='chargeur')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def save(self, *args, **kwargs):
        if self._state.adding and not self.user_id:
            with transaction.atomic():
                self.user_id = generate_user_id()
                self.full_clean()
                super().save(*args, **kwargs)
            return
        super().save(*args, **kwargs)


matricule_fiscal_validator = RegexValidator(
    regex=r'^\d{7}[/ -]?[A-Za-z][/ -]?[ABDNPEabdnpe][/ -]?[MPCNEmpcne][/ -]?\d{3}$',
    message="Format non conforme",
)


class Entreprise(models.Model):
    raison_sociale = models.CharField(max_length=200)
    matricule_fiscal = models.CharField(max_length=17, unique=True, validators=[matricule_fiscal_validator])
    type_entreprise = models.CharField(max_length=20, choices=[
        ('chargeur', 'Chargeur'),
        ('transporteur', 'Transporteur'),
    ])
    adresse = models.TextField(validators=[MinLengthValidator(20, "L'adresse doit contenir au moins 20 caractères")])
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    utilisateur = models.OneToOneField(Utilisateur, on_delete=models.CASCADE, related_name='entreprise')
    def __str__(self):
        return f"{self.raison_sociale}"
