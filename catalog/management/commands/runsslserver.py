import ssl
from pathlib import Path
from wsgiref.simple_server import WSGIRequestHandler, make_server

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.core.wsgi import get_wsgi_application
from django.contrib.staticfiles.handlers import StaticFilesHandler


class HTTPSRequestHandler(WSGIRequestHandler):
    def get_environ(self):
        environ = super().get_environ()
        environ['wsgi.url_scheme'] = 'https'
        return environ


class HTTPSApplication:
    def __init__(self, application):
        self.application = application

    def __call__(self, environ, start_response):
        environ['wsgi.url_scheme'] = 'https'
        return self.application(environ, start_response)


class Command(BaseCommand):
    help = 'Run the Django development app directly over HTTPS.'

    def add_arguments(self, parser):
        parser.add_argument('--host', default='127.0.0.1')
        parser.add_argument('--port', type=int, default=443)
        parser.add_argument(
            '--cert',
            type=Path,
            default=settings.BASE_DIR / 'certs' / 'localhost.crt',
        )
        parser.add_argument(
            '--key',
            type=Path,
            default=settings.BASE_DIR / 'certs' / 'localhost.key',
        )

    def handle(self, *args, **options):
        cert_path = options['cert']
        key_path = options['key']
        if not cert_path.is_file() or not key_path.is_file():
            raise CommandError(
                'TLS certificate or key not found. Generate certs/localhost.crt '
                'and certs/localhost.key as described in DJANGO_LABS.md.'
            )

        application = get_wsgi_application()
        if settings.DEBUG:
            application = StaticFilesHandler(application)
        application = HTTPSApplication(application)

        tls_context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        tls_context.load_cert_chain(certfile=cert_path, keyfile=key_path)

        try:
            server = make_server(
                options['host'],
                options['port'],
                application,
                handler_class=HTTPSRequestHandler,
            )
        except OSError as error:
            raise CommandError(
                f"Cannot bind HTTPS server to {options['host']}:{options['port']}: {error}"
            ) from error

        server.socket = tls_context.wrap_socket(server.socket, server_side=True)

        self.stdout.write(
            self.style.SUCCESS(
                f"HTTPS server listening at https://{options['host']}:{options['port']}/"
            )
        )
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            self.stdout.write('\nHTTPS server stopped.')
        finally:
            server.server_close()
