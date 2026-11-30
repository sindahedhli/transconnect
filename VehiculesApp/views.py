from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import ProtectedError
from django.shortcuts import render, get_object_or_404, redirect
from django.urls import reverse_lazy
from django.views.decorators.http import require_GET, require_POST
from django.views.generic import CreateView, UpdateView

from EntreprisesApp.mixins import TransporteurRequisMixin
from .forms import VehiculeForm
from .models import Vehicule

@require_GET
def liste_vehicules(request):
    vehicules = Vehicule.objects.select_related('entreprise').order_by('-created_at')
    return render(request, 'vehicules/liste.html', {'vehicules': vehicules})


@require_GET
def detail_vehicule(request, pk):
    vehicule = get_object_or_404(Vehicule.objects.select_related('entreprise'), pk=pk)
    offres = (
        vehicule.offres
        .select_related('expedition', 'transporteur')
        .order_by('-date_proposition')
    )
    return render(request, 'vehicules/detail.html', {'vehicule': vehicule, 'offres': offres})


@login_required
@require_POST
def supprimer_vehicule(request, pk):
    entreprise = getattr(request.user, 'entreprise', None)
    vehicule = get_object_or_404(Vehicule, pk=pk, entreprise=entreprise)   # filtre propriétaire
    immatriculation = vehicule.immatriculation
    try:
        vehicule.delete()
    except ProtectedError:
        messages.error(request, f"Impossible de supprimer {immatriculation} : il est utilisé dans une ou plusieurs offres.")
        return redirect('vehicules:detail', pk=pk)
    messages.success(request, f"Le véhicule {immatriculation} a été supprimé.")
    return redirect('vehicules:liste')


class VehiculesDeMonEntrepriseMixin:
    def get_queryset(self):
        return Vehicule.objects.filter(entreprise=self.request.user.entreprise)


class VehiculeCreateView(TransporteurRequisMixin, CreateView):
    model = Vehicule
    form_class = VehiculeForm
    template_name = 'vehicules/form.html'
    success_url = reverse_lazy('vehicules:liste')

    def form_valid(self, form):
        form.instance.entreprise = self.request.user.entreprise   # fixé côté serveur
        return super().form_valid(form)


class VehiculeUpdateView(TransporteurRequisMixin, VehiculesDeMonEntrepriseMixin, UpdateView):
    model = Vehicule
    form_class = VehiculeForm
    template_name = 'vehicules/form.html'
    success_url = reverse_lazy('vehicules:liste')