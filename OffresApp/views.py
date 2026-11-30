from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, get_object_or_404, redirect
from django.urls import reverse
from django.views.decorators.http import require_GET, require_POST
from django.views.generic import CreateView
from django.core.exceptions import ValidationError

from EntreprisesApp.mixins import TransporteurRequisMixin
from ExpeditionsApp.models import Expedition
from VehiculesApp.models import Vehicule
from .models import Offre


@require_GET
def liste_offres(request):
    offres = (
        Offre.objects
        .select_related('expedition', 'transporteur', 'vehicule')
        .order_by('-created_at')
    )
    return render(request, 'offres/liste.html', {'offres': offres})


@require_GET
def detail_offre(request, pk):
    offre = get_object_or_404(
        Offre.objects.select_related('expedition', 'transporteur', 'vehicule'), pk=pk
    )
    return render(request, 'offres/detail.html', {'offre': offre})


@login_required
@require_POST
def supprimer_offre(request, pk):
    entreprise = getattr(request.user, 'entreprise', None)
    offre = get_object_or_404(Offre, pk=pk, transporteur=entreprise)   # seulement SES offres
    offre.delete()
    messages.success(request, f"L'offre #{pk} a été supprimée.")
    return redirect('offres:liste')


class OffreCreateView(TransporteurRequisMixin, CreateView):
    model = Offre
    fields = ['expedition', 'vehicule', 'prix', 'delai_jours']
    template_name = 'offres/form.html'

    def get_entreprise_courante(self):
        return self.request.user.entreprise

    def get_initial(self):
        initial = super().get_initial()
        expedition_id = self.request.GET.get('expedition')   # pré-sélection depuis le détail
        if expedition_id:
            initial['expedition'] = expedition_id
        return initial

    def get_form(self, form_class=None):
        form = super().get_form(form_class)
        # on ne propose que SES véhicules disponibles et les expéditions publiées
        form.fields['vehicule'].queryset = Vehicule.objects.filter(
            entreprise=self.get_entreprise_courante(), disponible=True)
        form.fields['expedition'].queryset = Expedition.objects.filter(statut='publiee')
        return form

    def form_valid(self, form):
        # transporteur est vide pendant is_valid() : on le fixe puis on revalide
        form.instance.transporteur = self.get_entreprise_courante()
        try:
            form.instance.full_clean()
        except ValidationError as e:
            erreurs = e.message_dict if hasattr(e, 'error_dict') else {None: e.messages}
            for champ, messages_ in erreurs.items():
                for m in messages_:
                    form.add_error(champ if champ in form.fields else None, m)
            return self.form_invalid(form)
        return super().form_valid(form)

    def get_success_url(self):
        return reverse('expeditions:detail', kwargs={'reference': self.object.expedition.reference})