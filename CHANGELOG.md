# Changelog

## 0.2.0

- Inspect live `Signal.receivers` after Django has loaded, instead of monkey-patching `connect()`.
- Print signal name, sender, receiver qualname, module, file, and line.
- Add `--format json`, `--signal`, `--sender`, and `--hide-django`.
- Package `django_signalmap` as the importable module and declare Django as a dependency.
- Keep discovery independent of `INSTALLED_APPS` order.

## 0.1.1

- Initial public packaging attempt. These artifacts did not install `django_signalmap`.
