from django.urls import path
from . import views


urlpatterns = [
    path('', views.index, name='catalog'),
    path('catalog/', views.index, name='catalog'),
]
