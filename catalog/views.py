from django.http import HttpResponse
from django.shortcuts import render

from .models import Item


def index(request):
    item = Item.objects.all()

    if request.GET.get('sort') == 'price_asc':
        item = item.order_by('price')
    elif request.GET.get('sort') == 'price_des':
        item = item.order_by('-price')

    return render(request, 'test.html',
                  {'products': item, 'debug': request.GET.get('sort')})
