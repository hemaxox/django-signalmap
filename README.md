# Django SignalMap

Inspect every live Django signal receiver in a project: signal name, sender, receiver, and source location.

Django SignalMap reads `Signal.receivers` after Django has finished loading. It does not monkey-patch `connect()`, and app order in `INSTALLED_APPS` does not change the result.

## Installation

```bash
pip install django-signalmap
```

Add the app to `INSTALLED_APPS`:

```python
INSTALLED_APPS = [
    # ...
    "django_signalmap",
]
```

Import your signal modules the usual way, for example from `AppConfig.ready()`:

```python
class ShopConfig(AppConfig):
    name = "shop"

    def ready(self):
        import shop.signals
```

## Usage

```bash
python manage.py signalmap
```

Example output from `python manage.py signalmap --hide-django`:

```text
post_save
  sender: django.contrib.auth.models.User
    shop.signals.user_saved  /app/shop/signals.py:5

shop.signals.order_processed
  sender: *
    shop.signals.notify_customer  /app/shop/signals.py:11
    shop.signals.update_inventory  /app/shop/signals.py:15
```

Useful flags:

```bash
python manage.py signalmap --signal post_save
python manage.py signalmap --sender User
python manage.py signalmap --hide-django
python manage.py signalmap --format json
```

`--hide-django` keeps receivers defined in your project and third-party apps, and drops receivers defined inside Django.

## What the command reports

Each receiver line includes:

- signal name (`post_save`, `request_finished`, or `shop.signals.order_processed`)
- sender (`*` when the receiver listens to every sender)
- receiver module and qualified name
- source file and line, when Python can resolve them
- `async` and `dispatch_uid` when those apply

## Compatibility

- Python 3.10+
- Django 4.2+

## Development

```bash
python -m pip install -e ".[dev]"
pytest
```

## License

MIT
