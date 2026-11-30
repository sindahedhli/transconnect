from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from VehiculesApp.models import Vehicule
from .models import Entreprise, Utilisateur


class VehiculeInline(admin.TabularInline):
    model = Vehicule
    extra = 0
    fields = ("immatriculation", "type_vehicule", "capacite_kg", "disponible")


@admin.register(Entreprise)
class EntrepriseAdmin(admin.ModelAdmin):
    list_display = ("raison_sociale", "matricule_fiscal", "type_entreprise", "utilisateur", "created_at")
    list_filter = ("type_entreprise",)
    search_fields = ("raison_sociale", "matricule_fiscal")
    list_select_related = ("utilisateur",)
    ordering = ("-created_at",)
    date_hierarchy = "created_at"
    list_per_page = 25
    readonly_fields = ("created_at", "updated_at")
    inlines = [VehiculeInline]
    fieldsets = (
    ("Identité de l'entreprise", {
        "fields": ("raison_sociale", "matricule_fiscal", "type_entreprise"),
    }),
    ("Coordonnées et responsable", {
        "fields": ("adresse", "utilisateur"),
    }),
    ("Statut et horodatage", {
        "fields": ("created_at", "updated_at"),
        "classes": ("collapse",),
    }),
)

admin.site.site_header = 'TransConnect -- Administration'
admin.site.site_title = 'TransConnect'
admin.site.index_title = 'Espace de pilotage des opérations'

@admin.register(Utilisateur)
class UtilisateurAdmin(UserAdmin):
    list_display = ("user_id", "username", "email", "role", "telephone", "is_active")
    list_filter = ("role", "is_active")
    search_fields = ("user_id", "username", "email")
    ordering = ("user_id",)
    list_editable = ("is_active",)
    date_hierarchy = "created_at"
    list_per_page = 25
    fieldsets = UserAdmin.fieldsets + (("Infos supplémentaires", {"fields": ("role", "telephone")}),)
    add_fieldsets = UserAdmin.add_fieldsets + (("Infos supplémentaires", {"fields": ("email", "role", "telephone")}),)