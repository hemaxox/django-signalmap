import json
from io import StringIO

from django.core.management import call_command
from django.test import SimpleTestCase


class SignalMapCommandTests(SimpleTestCase):
    def test_text_output_includes_sender_and_source(self):
        stdout = StringIO()
        call_command("signalmap", "--signal", "post_save", "--sender", "User", stdout=stdout)
        output = stdout.getvalue()
        self.assertIn("post_save", output)
        self.assertIn("sender:", output)
        self.assertIn("User", output)
        self.assertIn("user_saved", output)
        self.assertIn("signals.py", output)

    def test_json_output_is_machine_readable(self):
        stdout = StringIO()
        call_command(
            "signalmap",
            "--format",
            "json",
            "--signal",
            "order_processed",
            stdout=stdout,
        )
        payload = json.loads(stdout.getvalue())
        receivers = {item["receiver"] for item in payload}
        self.assertEqual(receivers, {"notify_customer", "update_inventory"})
        self.assertTrue(all("path" in item and "sender" in item for item in payload))

    def test_hide_django_flag(self):
        stdout = StringIO()
        call_command("signalmap", "--hide-django", stdout=stdout)
        output = stdout.getvalue()
        self.assertIn("user_saved", output)
        self.assertNotIn("django.contrib.auth.models.update_last_login", output)
