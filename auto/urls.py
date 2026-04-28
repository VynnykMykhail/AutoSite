from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name=''),
    path('favorites', views.favorites_page),
]