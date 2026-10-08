# Лабораторные работы по Web-программированию на Django

Практическая часть методички адаптирована к существующему мебельному каталогу. Вместо Java EE, Tomcat, Maven и GWT используются Django, его ORM, шаблоны, сессии и JSON API.

| № | Задание для Django | Реализация в проекте |
|---|---|---|
| 1 | Подготовить Python-окружение, запустить web-приложение на нестандартном порту и открыть его в браузере. | `manage.py`; запуск на `127.0.0.1:8081` |
| 2 | Разобрать структуру Django-проекта, настроить базу и применить миграции вместо сборки WAR-архива. | `FurnitureProject/settings.py`, `catalog/migrations/`, SQLite для локального запуска или PostgreSQL при заданном `DB_NAME` |
| 3 | Получить список товаров из базы, отобразить его и обрабатывать GET-параметры поиска, категории, цены и сортировки. | `catalog/models.py`, `catalog/views.py`, `catalog/forms.py`, `catalog/templates/catalog.html` |
| 4 | Добавить выбор русского или английского языка и локализовать основные элементы интерфейса. | `FurnitureProject/settings.py`, `catalog/translations.py`, переключатель языка в шаблонах |
| 5 | Использовать Django-шаблоны для страницы каталога и подробной страницы товара; проверять входные параметры и корректно обрабатывать отсутствующий товар. | `catalog/templates/`, `catalog/views.py`; неверные фильтры дают HTTP 400, неизвестный товар — HTTP 404 |
| 6 | Добавить вход пользователя, закрытую страницу избранного и настройку HTTPS для размещения за TLS-прокси. | Django `LoginView`/`LogoutView`, `@login_required`, `SECURE_SSL_REDIRECT` и secure-cookie настройки |
| 7 | Сохранять избранные товары между запросами через сессию и cookie сессии; не помещать пароль в cookie. | `catalog/views.py`, POST-форма в карточке товара |
| 8 | Реализовать асинхронное получение и показ результатов на клиенте вместо GWT/RPC. | `catalog/views.py` (`products_api`), `catalog/static/catalog/catalog.js` |
| 9 | Проверить представления, фильтры, API, вход, язык, избранное и HTTPS-перенаправление автоматическими тестами. | `catalog/tests.py` |

## Запуск и демонстрация первой лабораторной

Из каталога проекта в PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
python manage.py check
python manage.py migrate
python manage.py runserver 127.0.0.1:8081
```

Открыть `http://127.0.0.1:8081/`. Для наглядного повторного изменения порта остановить сервер `Ctrl+C` и запустить его, например, на `8090`:

```powershell
python manage.py runserver 127.0.0.1:8090
```

В адресной строке браузера порт также меняется на `8090`. Это аналог изменения HTTP-порта Tomcat в `server.xml`; отдельный файл конфигурации для порта Django не нужен.

## Пользователи, база данных и HTTPS

- Для локального запуска без настроенного PostgreSQL используется `db.sqlite3`. При наличии `DB_NAME` приложение использует PostgreSQL и переменные `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT`.
- Создать пользователя для входа можно командой `python manage.py createsuperuser`.
- `DEBUG` по умолчанию включён для локальной разработки. Перед размещением приложения нужно задать собственные `SECRET_KEY`, `DEBUG=False`, `ALLOWED_HOSTS` и настройки базы через переменные окружения.
- Django development server обслуживает HTTP и не заменяет TLS-сервер. `SECURE_SSL_REDIRECT=true`, secure cookies и `TRUST_X_FORWARDED_PROTO=true` включаются только за настроенным HTTPS reverse proxy, который завершает TLS и перезаписывает `X-Forwarded-Proto`.

Проверка:

```powershell
python manage.py test catalog
python manage.py makemigrations --check --dry-run
```
