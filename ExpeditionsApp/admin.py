from django.contrib import admin
from .models import Expedition
from django.utils import timezone

class EnRetardFilter(admin.SimpleListFilter):
    title= 'en retard'
    parameter_name= 'en_retard'
    def lookups(self, request, model_admin):
        return [('oui' , 'Oui'), ('non', 'Non')]
    def queryset(self, request, queryset):
        aujourd_hui= timezone.now().date()
        if self.value()=='oui':
            return queryset.filter(statut='publiee',
            date_souhaitee__lt=aujourd_hui)
        if self.value()=='non':
                    return queryset.exclude(statut='publiee',
                    date_souhaitee__lt=aujourd_hui)
        return queryset

@admin.register(Expedition)
class ExpeditionAdmin(admin.ModelAdmin):
    list_display = ("reference", "ville_depart", "ville_arrivee", "entreprise",
                    "poids_kg", "date_souhaitee", "statut")
    list_filter = ("statut", EnRetardFilter,)
    search_fields = ("reference", "ville_depart", "ville_arrivee", "entreprise__raison_sociale")
    list_select_related = ("entreprise",)
    readonly_fields=("created_at","reference","updated_at",)
    autocomplete_fields=("entreprise" ,)
    fieldsets = (
    ("Expédition", {
        "fields": ("reference", "entreprise", "description"),
    }),
    ("Itinéraire et poids", {
        "fields": ("ville_depart", "ville_arrivee", "poids_kg", "date_souhaitee"),
    }),
    ("Statut et horodatage", {
        "fields": ("statut", "created_at", "updated_at"),
        "classes": ("collapse",),
    }),
)
    

   