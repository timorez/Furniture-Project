from django.urls import path
from . import views


urlpatterns = [
    path('api/products/', views.products_api, name='products_api'),
    path('favorites/', views.favorites, name='favorites'),
    path('favorites/<int:id>/toggle/', views.toggle_favorite, name='toggle_favorite'),
    path('', views.catalog, name='catalog'),
    path('catalog/', views.catalog, name='catalog'),
    path('product/<int:id>/', views.product, name='product'),
]
