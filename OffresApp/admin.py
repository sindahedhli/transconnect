import csv
from django.contrib import admin
from django.http import HttpResponse
from django.utils.html import format_html
from .models import Offre


@admin.action(description="Exporter la sélection en CSV")
def exporter_offres_csv(modeladmin, request, queryset):
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="offres.csv"'
    writer = csv.writer(response)
    writer.writerow(['reference_expedition', 'transporteur', 'prix', 'statut'])
    for offre in queryset.select_related('expedition', 'transporteur'):
        writer.writerow([offre.expedition.reference, offre.transporteur.raison_sociale,
                         offre.prix, offre.statut])
    return response


@admin.register(Offre)
class OffreAdmin(admin.ModelAdmin):
    list_display = ("id", "expedition", "transporteur_nom", "vehicule", "prix",
                    "delai_jours", "statut_colore", "date_proposition")
    list_filter = ("statut",)
    search_fields = ("expedition__reference", "transporteur__raison_sociale", "vehicule__immatriculation")
    list_select_related = ("expedition", "transporteur", "vehicule")
    ordering = ("-created_at",)
    date_hierarchy = "date_proposition"
    list_per_page = 25
    autocomplete_fields = ("expedition", "transporteur", "vehicule")
    actions = [exporter_offres_csv]
    readonly_fields=("created_at","updated_at","date_proposition","statut_colore",)
    fieldsets = (
        ("Offre", {
            "fields": ("expedition", "transporteur", "vehicule"),
        }),
        ("Conditions", {
            "fields": ("prix", "delai_jours", "statut"),
        }),
        ("Horodatage", {
            "fields": ("statut_colore", "date_proposition", "created_at", "updated_at"),
            "classes": ("collapse",),
        }),
    )

    def get_readonly_fields(self, request, obj=None):
        base = list(self.readonly_fields)
        if obj and obj.statut == 'acceptee':
            return base + ['prix', 'delai_jours']
        return base

    @admin.display(description="Transporteur", ordering="transporteur__raison_sociale")
    def transporteur_nom(self, obj):
        return obj.transporteur.raison_sociale

    @admin.display(description="Statut", ordering="statut")
    def statut_colore(self, obj):
        couleurs = {
            'proposee': '#F0AD4E', 'acceptee': '#5CB85C',
            'refusee': '#D9534F', 'retiree': '#777777',
        }
        return format_html(
            '<span style="color:white;background:{};padding:3px 8px;border-radius:4px;">{}</span>',
            couleurs.get(obj.statut, '#999'), obj.get_statut_display(),
        )