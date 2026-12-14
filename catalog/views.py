import json

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.conf import settings
from django.db.models import Count
from django.http import Http404, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_GET, require_POST

from .models import Item, Category
from .forms import CatalogFilterForm, ItemCreateForm
from .translations import get_ui_text

COOKIE_NAME = 'favorite_product_ids'
COOKIE_MAX_AGE = 60 * 60 * 24 * 30  # 30 дней


def _get_favorites_from_cookies(request):
    """Получить список ID избранных товаров из кук."""
    raw = request.COOKIES.get(COOKIE_NAME, '[]')
    try:
        data = json.loads(raw)
        if isinstance(data, list):
            return [str(x) for x in data]
    except (json.JSONDecodeError, TypeError):
        pass
    return []


def _set_favorites_cookie(response, favorite_ids):
    """Установить куку с избранными товарами."""
    response.set_cookie(
        COOKIE_NAME,
        json.dumps(sorted(favorite_ids)),
        max_age=COOKIE_MAX_AGE,
        httponly=False,
        samesite='Lax',
        # В продакшене с HTTPS можно включить secure:
        # secure=not settings.DEBUG,
    )
    return response


def _categories():
    return list(Category.objects.annotate(count=Count('items')).order_by('-id'))


def _products_for_form(filter_form):
    cleaned_data = filter_form.cleaned_data
    items = Item.objects.select_related('category').all()
    if cleaned_data['q']:
        items = items.filter(title__icontains=cleaned_data['q'])
    if cleaned_data['category']:
        items = items.filter(category_id__in=cleaned_data['category'])
    max_price = cleaned_data['slider'] if cleaned_data['slider'] is not None else 100000
    items = items.filter(price__lte=max_price)
    if cleaned_data['sort'] == 'price_asc':
        items = items.order_by('price', 'id')
    elif cleaned_data['sort'] == 'price_desc':
        items = items.order_by('-price', 'id')
    return items


def catalog(request):
    categories = _categories()
    filter_form = CatalogFilterForm(request.GET, categories=categories)
    is_valid = filter_form.is_valid()
    context = {
        'products': _products_for_form(filter_form) if is_valid else Item.objects.none(),
        'current_sort': filter_form.cleaned_data.get('sort', '') if is_valid else '',
        'categories': categories,
        'selected_categories': filter_form.cleaned_data.get('category', []) if is_valid else [],
        'slider_value': (
            filter_form.cleaned_data['slider']
            if is_valid and filter_form.cleaned_data['slider'] is not None
            else 100000
        ),
        'query': filter_form.cleaned_data.get('q', '') if is_valid else '',
        'filter_errors': filter_form.errors,
        'ui': get_ui_text(request.LANGUAGE_CODE),
        'favorites_mode': False,
        'demo_product_form_enabled': settings.DEBUG,
    }
    return render(request, 'catalog.html', context, status=200 if is_valid else 400)


def product(request, id):
    item = get_object_or_404(Item, id=id)
    favorite_ids = _get_favorites_from_cookies(request)
    context = {
        'product': item,
        'is_favorite': str(item.pk) in favorite_ids,
        'ui': get_ui_text(request.LANGUAGE_CODE),
    }
    return render(request, 'product.html', context)


def add_product(request):
    if not settings.DEBUG:
        raise Http404
    form = ItemCreateForm(request.POST or None, request.FILES or None)
    if request.method == 'POST' and form.is_valid():
        item = form.save()
        messages.success(request, get_ui_text(request.LANGUAGE_CODE)['product_created'])
        return redirect(item.get_absolute_url())
    return render(request, 'add_product.html', {
        'form': form,
        'ui': get_ui_text(request.LANGUAGE_CODE),
    }, status=400 if request.method == 'POST' else 200)


@require_GET
def products_api(request):
    categories = _categories()
    filter_form = CatalogFilterForm(request.GET, categories=categories)
    if not filter_form.is_valid():
        return JsonResponse(
            {'errors': filter_form.errors.get_json_data()},
            status=400,
        )
    products = _products_for_form(filter_form)
    return JsonResponse({
        'count': products.count(),
        'products': [
            {
                'id': item.pk,
                'title': item.title,
                'shortdesc': item.shortdesc,
                'price': item.price,
                'image_url': item.image.url if item.image else '',
                'url': item.get_absolute_url(),
            }
            for item in products
        ],
    })


@require_GET
@login_required
def favorites(request):
    categories = _categories()
    favorite_ids = _get_favorites_from_cookies(request)
    products = Item.objects.select_related('category').filter(pk__in=favorite_ids)
    filter_form = CatalogFilterForm(categories=categories)
    return render(request, 'catalog.html', {
        'products': products,
        'categories': categories,
        'selected_categories': [],
        'slider_value': 100000,
        'query': '',
        'current_sort': '',
        'filter_errors': filter_form.errors,
        'ui': get_ui_text(request.LANGUAGE_CODE),
        'favorites_mode': True,
    })


@require_POST
def toggle_favorite(request, id):
    item = get_object_or_404(Item, id=id)
    favorite_ids = set(_get_favorites_from_cookies(request))
    product_id = str(item.pk)

    if product_id in favorite_ids:
        favorite_ids.remove(product_id)
        messages.success(request, get_ui_text(request.LANGUAGE_CODE)['favorite_removed'])
    else:
        favorite_ids.add(product_id)
        messages.success(request, get_ui_text(request.LANGUAGE_CODE)['favorite_added'])

    response = redirect('product', id=item.pk)
    _set_favorites_cookie(response, favorite_ids)
    return response
