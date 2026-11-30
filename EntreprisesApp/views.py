from django.contrib.auth import login
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.views.decorators.http import require_GET
from django.views.generic import CreateView

from .forms import InscriptionForm
from .models import Entreprise


@require_GET
def liste_entreprises(request):
    entreprises = Entreprise.objects.select_related('utilisateur').order_by('raison_sociale')
    return render(request, 'entreprises/liste.html', {'entreprises': entreprises})


@require_GET
def detail_entreprise(request, pk):
    entreprise = get_object_or_404(Entreprise.objects.select_related('utilisateur'), pk=pk)
    vehicules = entreprise.vehicules.order_by('immatriculation')
    expeditions = entreprise.expeditions.order_by('-created_at')
    offres = entreprise.offres.select_related('expedition').order_by('-created_at')
    return render(request, 'entreprises/detail.html', {
        'entreprise': entreprise,
        'vehicules': vehicules,
        'expeditions': expeditions,
        'offres': offres,
    })

class InscriptionView(CreateView):
    form_class = InscriptionForm
    template_name = 'registration/inscription.html'
    success_url = reverse_lazy('entreprises:ajouter')

    def form_valid(self, form):
        response = super().form_valid(form)   # crée l'utilisateur (self.object)
        login(self.request, self.object)      # ouvre directement sa session
        return response


class EntrepriseCreateView(LoginRequiredMixin, CreateView):
    model = Entreprise
    fields = ['raison_sociale', 'matricule_fiscal', 'type_entreprise', 'adresse']
    template_name = 'entreprises/form.html'
    success_url = reverse_lazy('expeditions:liste')

    def dispatch(self, request, *args, **kwargs):
        # relation 1-1 : un compte ne peut avoir qu'une entreprise
        if hasattr(request.user, 'entreprise'):
            return redirect('entreprises:detail', pk=request.user.entreprise.pk)
        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form):
        form.instance.utilisateur = self.request.user   # jamais choisi par le client
        return super().form_valid(form)