from django.contrib import admin
from django.contrib import messages  
from django.core.exceptions import ValidationError 
from django.db.models import Q
from django.utils import timezone
from django.utils.html import format_html  

from OffresApp.models import Offre  
from .models import Expedition


class EnRetardFilter(admin.SimpleListFilter):
    title = 'En retard'
    parameter_name = 'en_retard'

    def lookups(self, request, model_admin):
        return (
            ('oui', 'Oui'),
            ('non', 'Non'),
        )

    def queryset(self, request, queryset):
        aujourd_hui = timezone.now().date()
        en_retard = Q(statut='publiee', date_souhaitee__lt=aujourd_hui)
        if self.value() == 'oui':
            return queryset.filter(en_retard)
        if self.value() == 'non':
            return queryset.exclude(en_retard)
        return queryset


class OffreInline(admin.StackedInline):
    model = Offre
    extra = 0
    fk_name = 'expedition'
    readonly_fields = ('transporteur', 'vehicule', 'prix', 'delai_jours', 'statut')
    show_change_link = True
    can_delete = False


@admin.action(description="Clôturer les expéditions sélectionnées")
def cloturer_expeditions(modeladmin, request, queryset):
    cloturees = 0
    ignorees = queryset.exclude(statut='en_cours').count()
    for expedition in queryset.filter(statut='en_cours'):
        expedition.statut = 'livree'
        try:
            expedition.full_clean()
            expedition.save()
        except ValidationError as e:
            modeladmin.message_user(
                request, f"{expedition.reference} : {e}", level=messages.ERROR
            )
        else:
            cloturees += 1
    modeladmin.message_user(
        request,
        f"{cloturees} expédition(s) clôturée(s), {ignorees} ignorée(s) (statut différent de « en cours »).",
        level=messages.SUCCESS,
    )


@admin.register(Expedition)
class ExpeditionAdmin(admin.ModelAdmin):
    autocomplete_fields = ('entreprise',)
    list_display = (
        'reference', 'ville_depart', 'ville_arrivee', 'statut',
        'entreprise', 'statut_colore' 
    )
    list_filter = ('statut', 'ville_depart', 'ville_arrivee', EnRetardFilter,'date_souhaitee')
    readonly_fields = ('created_at', 'updated_at', 'reference')
    search_fields = ('reference', 'ville_depart', 'ville_arrivee', 'entreprise__raison_sociale')
    fieldsets = (
        ("Expédition", {"fields": ("reference", "entreprise", "description")}),
        ("Itinéraire et poids", {"fields": ("ville_depart", "ville_arrivee", "poids_kg", "date_souhaitee")}),
        ("Statut et horodatage", {
            "fields": ("statut", "created_at", "updated_at"),
            "classes": ("collapse",),
        }),
    )
    list_editable = ('statut',) 
    ordering = ('-created_at',)  
    date_hierarchy = 'date_souhaitee' 
    list_per_page = 25 
    inlines = [OffreInline]  
    actions = [cloturer_expeditions]  


    @admin.display(description='Statut (badge)')
    def statut_colore(self, obj):
        couleurs = {
            'publiee': '#F0AD4E', 'attribuee': '#5BC0DE',
            'en_cours': '#337AB7', 'livree': '#5CB85C',
            'annulee': '#D9534F',
        }
        return format_html(
            '<span style="color:white;background:{};padding:3px 8px;border-radius:4px;">{}</span>',
            couleurs.get(obj.statut, '#999'), obj.get_statut_display(),
        )