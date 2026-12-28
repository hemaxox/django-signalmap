from django.contrib.auth.models import User
from django.test import SimpleTestCase

from django_signalmap.discovery import discover_bindings
from tests.testapp.signals import duplicate_names, order_processed, uid_signal


class DiscoveryTests(SimpleTestCase):
    def test_finds_model_receiver_with_sender_and_location(self):
        bindings = discover_bindings(signal_filter="post_save", sender_filter="User")
        match = [
            binding
            for binding in bindings
            if binding.receiver == "user_saved" and binding.module == "tests.testapp.signals"
        ]
        self.assertEqual(len(match), 1)
        binding = match[0]
        self.assertEqual(binding.signal, "post_save")
        self.assertEqual(binding.sender, f"{User.__module__}.{User.__name__}")
        self.assertTrue(binding.path.endswith("tests/testapp/signals.py"))
        self.assertIsInstance(binding.line, int)

    def test_finds_custom_signal_receivers_without_manual_name(self):
        bindings = discover_bindings(signal_filter="order_processed")
        receivers = {binding.receiver for binding in bindings}
        self.assertEqual(receivers, {"notify_customer", "update_inventory"})
        self.assertTrue(all(binding.sender == "*" for binding in bindings))
        self.assertTrue(all(binding.signal.endswith("order_processed") for binding in bindings))

    def test_keeps_receivers_that_share_a_function_name(self):
        bindings = discover_bindings(signal_filter="duplicate_names")
        receivers = {binding.receiver for binding in bindings}
        self.assertEqual(
            receivers,
            {"InvoiceHandlers.handle", "ShipmentHandlers.handle"},
        )

    def test_records_dispatch_uid(self):
        bindings = discover_bindings(signal_filter="uid_signal")
        self.assertEqual(len(bindings), 1)
        self.assertEqual(bindings[0].dispatch_uid, "tests.uid_receiver")
        self.assertEqual(bindings[0].receiver, "uid_receiver")

    def test_disconnect_removes_receiver_from_live_map(self):
        def temporary(sender, **kwargs):
            return None

        order_processed.connect(temporary, weak=False)
        try:
            before = {
                binding.receiver
                for binding in discover_bindings(signal_filter="order_processed")
            }
            self.assertTrue(any(name.endswith("temporary") for name in before))

            order_processed.disconnect(temporary)
            after = {
                binding.receiver
                for binding in discover_bindings(signal_filter="order_processed")
            }
            self.assertFalse(any(name.endswith("temporary") for name in after))
        finally:
            order_processed.disconnect(temporary)

    def test_hide_django_keeps_project_receivers(self):
        bindings = discover_bindings(hide_django=True)
        self.assertTrue(bindings)
        self.assertTrue(all(not binding.module.startswith("django.") for binding in bindings))
        self.assertTrue(any(binding.receiver == "user_saved" for binding in bindings))

    def test_duplicate_signal_objects_are_not_required(self):
        self.assertGreaterEqual(len(duplicate_names.receivers), 2)
        self.assertGreaterEqual(len(uid_signal.receivers), 1)
