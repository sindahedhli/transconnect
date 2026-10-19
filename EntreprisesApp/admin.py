from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import Entreprise, Utilisateur

admin.site.site_header= 'TransConnect -- Administration'
admin.site.site_title = 'transConnect'

@admin.register(Entreprise)
class EntrepriseAdmin(admin.ModelAdmin):
    list_display = ('raison_sociale', 'matricule_fiscal', 'type_entreprise', 'gerant')
    list_filter = ("type_entreprise",)
    search_fields = ("raison_sociale", "matricule_fiscal")
    list_select_related = ("gerant",)
    readonly_fields=("created_at","updated_at",)
    fieldsets = (
    ("Identité de l'entreprise", {
        "fields": ("raison_sociale", "matricule_fiscal", "type_entreprise"),
    }),
    ("Coordonnées et gérant", {
        "fields": ("adresse", "gerant"),
    }),
    ("Statut et horodatage", {
        "fields": ("created_at", "updated_at"),
        "classes": ("collapse",),
    }),
)


@admin.register(Utilisateur)
class UtilisateurAdmin(UserAdmin):
    list_display = ("user_id", "username", "email", "role", "telephone", "is_active")
    list_filter = ("role", "is_active")
    search_fields = ("user_id", "username", "email")
    ordering = ("user_id",)
    fieldsets = UserAdmin.fieldsets + (("Infos supplémentaires", {"fields": ("role", "telephone")}),)
    add_fieldsets = UserAdmin.add_fieldsets + (("Infos supplémentaires", {"fields": ("email", "role", "telephone")}),)

