from django.urls import path
from . import views

urlpatterns = [
    path('principal/', views.dashboard_principal, name='dashboard-principal'),
]
