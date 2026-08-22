from django.db.models import Count, QuerySet
from django.http import HttpResponse
from django.shortcuts import render
from unicodedata import category
from django.shortcuts import get_object_or_404

from .models import Item, Category


def catalog_filter(items: QuerySet, params: dict):

    sort_query = params["sort_query"]
    category_query = params["category_query"]
    slider_value = params["slider_value"]

    if sort_query == 'price_asc':
        items = items.order_by('price')
    elif sort_query == 'price_desc':
        items = items.order_by('-price')

    if category_query:
        try:
            items = items.filter(category__in=category_query)
        except ValueError:
            pass

    if slider_value:
        try:
            items = items.filter(price__lte=slider_value)
        except ValueError:
            items = items.filter(price__lte=100000)

    return items


def catalog(request):
    items = Item.objects.all()
    categories = Category.objects.all().annotate(count=Count('items')).order_by('-id')

    sort_query = request.GET.get('sort')
    category_query = request.GET.getlist('category')
    slider_value = request.GET.get('slider', 100000)

    params = {"sort_query": sort_query,
              "category_query": category_query,
              "slider_value": slider_value}

    items = catalog_filter(items, params)

    context = {
        'products': items,
        'sort': sort_query,
        'categories': categories,
        'selected_categories': category_query,
        'slider_value': slider_value
    }

    return render(request, 'catalog.html', context)


def product(request, id):

    item = get_object_or_404(Item, id=id)

    context = {
        'product': item,
    }

    return render(request, 'product.html', context)