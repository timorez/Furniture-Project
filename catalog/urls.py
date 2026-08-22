from django.urls import path
from . import views


urlpatterns = [
    path('', views.catalog, name='catalog'),
    path('catalog/', views.catalog, name='catalog'),
    path('product/<int:id>', views.product, name='product'),
]
