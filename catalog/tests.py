from django.contrib.auth import get_user_model
from django.test import TestCase, override_settings
from django.urls import reverse
import json

from .models import Category, Item


class CatalogTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.category = Category.objects.create(title='Стулья')
        cls.other_category = Category.objects.create(title='Столы')
        cls.chair = Item.objects.create(
            title='Дубовый стул',
            price=12000,
            category=cls.category,
            description='Стул из дуба',
            image='',
        )
        cls.table = Item.objects.create(
            title='Журнальный стол',
            price=30000,
            category=cls.other_category,
            description='Стол из дерева',
            image='',
        )
        cls.expensive_item = Item.objects.create(
            title='Диван премиум',
            price=150000,
            category=cls.category,
            description='Диван из премиальных материалов',
            image='',
        )

    def test_catalog_displays_products(self):
        response = self.client.get(reverse('catalog'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.chair.title)
        self.assertContains(response, self.table.title)
        self.assertNotContains(response, self.expensive_item.title)

    def test_add_product_form_is_available_without_login(self):
        with self.settings(DEBUG=True):
            return self._assert_add_product_form_is_available()

    def _assert_add_product_form_is_available(self):
        response = self.client.get(reverse('add_product'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'enctype="multipart/form-data"')
        self.assertContains(response, 'csrfmiddlewaretoken')

    def test_add_product_post_creates_item_and_redirects_to_detail(self):
        with self.settings(DEBUG=True):
            response = self.client.post(reverse('add_product'), {
                'title': 'Тестовый шкаф',
                'price': '42000',
                'category': str(self.category.pk),
                'description': 'Шкаф из массива дерева',
                'shortdesc': 'Деревянный шкаф',
            })

        self.assertEqual(response.status_code, 302)
        created_item = Item.objects.get(title='Тестовый шкаф')
        self.assertEqual(created_item.price, 42000)
        self.assertEqual(created_item.category, self.category)
        self.assertRedirects(response, reverse('product', args=[created_item.pk]))

    def test_add_product_post_rejects_invalid_price(self):
        with self.settings(DEBUG=True):
            response = self.client.post(reverse('add_product'), {
                'title': 'Неверный товар',
                'price': '-1',
                'category': str(self.category.pk),
                'description': 'Описание',
                'shortdesc': 'Краткое описание',
            })

        self.assertEqual(response.status_code, 400)
        self.assertFalse(Item.objects.filter(title='Неверный товар').exists())
        self.assertTrue(response.context['form'].errors['price'])

    def test_add_product_form_is_disabled_when_debug_is_off(self):
        response = self.client.get(reverse('add_product'))

        self.assertEqual(response.status_code, 404)

    def test_catalog_filters_and_sorts_products(self):
        response = self.client.get(reverse('catalog'), {
            'q': 'стул',
            'category': str(self.category.pk),
            'slider': '15000',
            'sort': 'price_asc',
        })

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.chair.title)
        self.assertNotContains(response, self.table.title)

    def test_invalid_catalog_filters_return_bad_request(self):
        response = self.client.get(reverse('catalog'), {'slider': 'not-a-number'})

        self.assertEqual(response.status_code, 400)
        self.assertContains(response, 'Проверьте значения фильтров.', status_code=400)

    def test_product_detail_returns_not_found_for_unknown_id(self):
        response = self.client.get(reverse('product', args=[99999]))

        self.assertEqual(response.status_code, 404)

    def test_product_detail_displays_favorite_action(self):
        response = self.client.get(reverse('product', args=[self.chair.pk]))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'В избранное')

    def test_product_api_returns_filtered_json(self):
        response = self.client.get(reverse('products_api'), {
            'category': str(self.category.pk),
            'sort': 'price_desc',
        })

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()['count'], 1)
        self.assertEqual(response.json()['products'][0]['title'], self.chair.title)
        self.assertEqual(
            response.json()['products'][0]['url'],
            reverse('product', args=[self.chair.pk]),
        )

    def test_invalid_product_api_filters_return_json_error(self):
        response = self.client.get(reverse('products_api'), {'sort': 'unknown'})

        self.assertEqual(response.status_code, 400)
        self.assertIn('errors', response.json())

    def test_favorites_are_stored_in_cookies(self):
        # Добавляем товар в избранное
        response = self.client.post(
            reverse('toggle_favorite', args=[self.chair.pk]),
            follow=True,
        )

        self.assertEqual(response.status_code, 200)

        # ВАЖНО: используем self.client.cookies, а не response.cookies
        # Потому что кука устанавливается в редиректе (302),
        # а response — это уже финальный GET-ответ после follow=True
        self.assertIn('favorite_product_ids', self.client.cookies)
        cookie_value = self.client.cookies['favorite_product_ids'].value
        favorite_ids = json.loads(cookie_value)
        self.assertEqual(favorite_ids, [str(self.chair.pk)])

        self.assertContains(response, 'Убрать из избранного')

        # Удаляем товар из избранного
        self.client.post(
            reverse('toggle_favorite', args=[self.chair.pk]),
            follow=True,
        )

        cookie_value = self.client.cookies['favorite_product_ids'].value
        favorite_ids = json.loads(cookie_value)
        self.assertEqual(favorite_ids, [])

    def test_language_switch_localizes_catalog(self):
        self.client.post('/i18n/setlang/', {'language': 'en', 'next': '/'})

        response = self.client.get(reverse('catalog'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Catalog')
        self.assertEqual(self.client.cookies['django_language'].value, 'en')

    @override_settings(SECURE_SSL_REDIRECT=True)
    def test_ssl_redirect_can_be_enabled_for_a_tls_terminating_proxy(self):
        response = self.client.get(reverse('catalog'))

        self.assertEqual(response.status_code, 301)
        self.assertTrue(response['Location'].startswith('https://'))
