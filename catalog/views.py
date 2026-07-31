from django.db.models import Count
from django.http import HttpResponse
from django.shortcuts import render
from unicodedata import category

from .models import Item, Category


def index(request):
    items = Item.objects.all()
    categories = Category.objects.all().annotate(count=Count('items')).order_by('-id')

    if request.GET.get('sort') == 'price_asc':
        items = items.order_by('price')
    elif request.GET.get('sort') == 'price_des':
        items = items.order_by('-price')

    return render(request, 'test.html',
                  {'products': items, 'sort': request.GET.get('sort'),
                   'categories': categories})
