from django.db.models import Count
from django.http import HttpResponse
from django.shortcuts import render
from unicodedata import category

from .models import Item, Category


def index(request):
    items = Item.objects.all()
    categories = Category.objects.all().annotate(count=Count('items')).order_by('-id')

    sort_query = request.GET.get('sort')
    category_query = request.GET.getlist('category')
    slider_value = request.GET.get('slider')


    if sort_query == 'price_asc':
        items = items.order_by('price')
    elif sort_query == 'price_desc':
        items = items.order_by('-price')

    if category_query:
        items = items.filter(category__in=category_query)

    context = {'products': items,
               'sort': request.GET.get('sort'),
               'categories': categories,
               'selected_categories': category_query,
               'slider_value': slider_value}

    return render(request, 'catalog.html', context)
