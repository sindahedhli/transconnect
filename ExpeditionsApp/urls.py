from django.urls import path
from . import views 


app_name = 'expeditions'

urlpatterns = [
    # --- Partie 1 : FBV (workshop) ---
    path('', views.liste_expeditions, name='liste'),
    
    path('create/', views.ExpeditionCreateView.as_view(), name='create'),
    path('listview/', views.ExpeditionListView.as_view(), name='liste_cbv'),
    path('<str:reference>/', views.detail_expedition, name='detail'),
    path('<str:reference>/supprimer/', views.supprimer_expedition, name='supprimer'),

    # --- Partie 2 : CBV  ---
    path('<int:pk>/update/', views.ExpeditionUpdateView.as_view(), name='update'),
    path('<int:pk>/deleteview/', views.ExpeditionDeleteView.as_view(), name='supprimer_cbv'),
    path('<int:pk>/detailview/', views.ExpeditionDetailView.as_view(), name='detail_cbv'),
    
]