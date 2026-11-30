from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import ProtectedError
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.views.decorators.http import require_POST
from django.views.generic import (
    CreateView, DeleteView, DetailView, ListView, UpdateView,
)

from EntreprisesApp.mixins import ChargeurRequisMixin
from OffresApp.models import Offre
from .forms import ExpeditionForm
from .models import Expedition


# ---------- FBV : lecture publique ----------

def liste_expeditions(request):
    expeditions = (
        Expedition.objects
        .filter(statut='publiee')
        .select_related('entreprise')
        .order_by('-created_at')
    )
    return render(request, 'expeditions/liste.html', {'expeditions': expeditions})


def detail_expedition(request, reference):
    expedition = get_object_or_404(
        Expedition.objects.select_related('entreprise'), reference=reference
    )
    offres = (
        Offre.objects.filter(expedition=expedition)
        .select_related('transporteur', 'vehicule')
        .order_by('-date_proposition')
    )
    return render(request, 'expeditions/detail.html',
                  {'expedition': expedition, 'offres': offres})


# ---------- FBV : suppression (connecté + propriétaire + POST) ----------

@login_required
@require_POST
def supprimer_expedition(request, reference):
    entreprise = getattr(request.user, 'entreprise', None)
    # filtre sur le propriétaire : l'expédition d'un autre => 404
    expedition = get_object_or_404(Expedition, reference=reference, entreprise=entreprise)
    try:
        expedition.delete()
    except ProtectedError:
        messages.error(request, "Suppression impossible : des objets liés la protègent.")
        return redirect('expeditions:detail', reference=reference)
    messages.success(request, f"Expédition {reference} supprimée.")
    return redirect('expeditions:liste')


# ---------- CBV ----------

class ExpeditionsDeMonEntrepriseMixin:
    def get_queryset(self):
        return Expedition.objects.filter(entreprise=self.request.user.entreprise)


class ExpeditionListView(ListView):
    model = Expedition
    template_name = 'expeditions/liste.html'
    context_object_name = 'expeditions'


class ExpeditionDetailView(DetailView):
    model = Expedition
    template_name = 'expeditions/detail.html'
    context_object_name = 'expedition'


class ExpeditionCreateView(ChargeurRequisMixin, CreateView):
    model = Expedition
    form_class = ExpeditionForm
    template_name = 'expeditions/form.html'
    success_url = reverse_lazy('expeditions:liste')

    def form_valid(self, form):
        form.instance.entreprise = self.request.user.entreprise
        return super().form_valid(form)


class ExpeditionUpdateView(ChargeurRequisMixin, ExpeditionsDeMonEntrepriseMixin, UpdateView):
    model = Expedition
    form_class = ExpeditionForm
    template_name = 'expeditions/form.html'
    success_url = reverse_lazy('expeditions:liste')


class ExpeditionDeleteView(ChargeurRequisMixin, ExpeditionsDeMonEntrepriseMixin, DeleteView):
    model = Expedition
    template_name = 'expeditions/confirm_delete.html'
    success_url = reverse_lazy('expeditions:liste')