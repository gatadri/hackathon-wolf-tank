from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'mermas', views.MermaViewSet, basename='merma')

urlpatterns = [
    path('', include(router.urls)),
]
