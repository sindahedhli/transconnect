from django.contrib import admin
from .models import Offre


@admin.register(Offre)
class OffreAdmin(admin.ModelAdmin):
    list_display = ("id", "expedition", "transporteur_nom", "vehicule", "prix",
                    "delai_jours", "statut", "date_proposition")
    list_filter = ("statut",)
    search_fields = ("expedition__reference", "transporteur__raison_sociale", "vehicule__immatriculation")
    list_select_related = ("expedition", "transporteur", "vehicule")
    readonly_fields=("created_at","updated_at","date_proposition",)
    fieldsets = (
        ("Offre", {
            "fields": ("expedition", "transporteur", "vehicule"),
        }),
        ("Conditions", {
            "fields": ("prix", "delai_jours", "statut"),
        }),
        ("Horodatage", {
            "fields": ("date_proposition", "created_at", "updated_at"),
            "classes": ("collapse",),
        }),
    )

    @admin.display(description="Transporteur", ordering="transporteur__raison_sociale")
    def transporteur_nom(self, obj):
        return obj.transporteur.raison_sociale