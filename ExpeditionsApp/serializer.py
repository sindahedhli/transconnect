from rest_framework import serializers
from django.utils import timezone
from .models import Expedition


class ExpeditionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Expedition
        fields = '__all__'
        read_only_fields = ['reference', 'created_at', 'updated_at']

    def validate_date_souhaitee(self, value):
        if self.instance is None and value < timezone.localdate():
            raise serializers.ValidationError(
                "La date souhaitée ne peut pas être dans le passé."
            )
        return value