import copy

from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework import serializers
from .models import Vehicule


class VehiculeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Vehicule
        fields = '__all__'
        read_only_fields = ['created_at', 'updated_at']

    def validate(self, attrs):
        # Applique les règles métier du modèle (clean) pour renvoyer une erreur 400 claire
        instance = copy.copy(self.instance) if self.instance else Vehicule()
        for champ, valeur in attrs.items():
            setattr(instance, champ, valeur)
        try:
            instance.clean()
        except DjangoValidationError as e:
            raise serializers.ValidationError(e.message_dict)
        return attrs
