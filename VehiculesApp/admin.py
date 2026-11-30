from django.contrib import admin
from .models import Vehicule


@admin.register(Vehicule)
class VehiculeAdmin(admin.ModelAdmin):
    list_display = ("immatriculation", "type_vehicule", "capacite_kg", "disponible", "entreprise_nom")
    list_filter = ("type_vehicule", "disponible")
    search_fields = ("immatriculation", "entreprise__raison_sociale")
    list_select_related = ("entreprise",)
    list_editable = ("disponible",)
    ordering = ("-created_at",)
    date_hierarchy = "created_at"
    list_per_page = 25
    autocomplete_fields = ("entreprise",)
    readonly_fields=("created_at", "updated_at",)
    fieldsets = (
        ("Véhicule", {
            "fields": ("immatriculation", "type_vehicule", "capacite_kg"),
        }),
        ("Disponibilité et propriétaire", {
            "fields": ("disponible", "entreprise"),
        }),
        ("Horodatage", {
            "fields": ("created_at", "updated_at"),
            "classes": ("collapse",),
        }),
    )
    @admin.display(description="Entreprise", ordering="entreprise__raison_sociale")
    def entreprise_nom(self, obj):
        return obj.entreprise.raison_sociale