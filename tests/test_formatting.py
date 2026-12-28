from django.test import SimpleTestCase

from django_signalmap.discovery import ReceiverBinding
from django_signalmap.formatting import format_bindings


class FormattingTests(SimpleTestCase):
    def test_empty_map_message(self):
        self.assertEqual(format_bindings([]), "No live signal receivers found.")

    def test_text_groups_by_signal_and_sender(self):
        bindings = [
            ReceiverBinding(
                signal="post_save",
                sender="django.contrib.auth.models.User",
                receiver="user_saved",
                module="shop.signals",
                path="/app/shop/signals.py",
                line=12,
                is_async=False,
                dispatch_uid=None,
            )
        ]
        output = format_bindings(bindings)
        self.assertIn("post_save\n", output)
        self.assertIn("  sender: django.contrib.auth.models.User\n", output)
        self.assertIn("shop.signals.user_saved  /app/shop/signals.py:12\n", output)
