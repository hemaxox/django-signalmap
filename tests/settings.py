SECRET_KEY = "django-signalmap-tests"
USE_TZ = True
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": ":memory:",
    }
}
INSTALLED_APPS = [
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "tests.testapp.apps.TestAppConfig",
    # Listed last on purpose: discovery must not depend on app order.
    "django_signalmap.apps.DjangoSignalMapConfig",
]
