from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import Signal, receiver

order_processed = Signal()


@receiver(post_save, sender=User)
def user_saved(sender, instance, **kwargs):
    return None


@receiver(order_processed)
def notify_customer(sender, **kwargs):
    return None


@receiver(order_processed)
def update_inventory(sender, **kwargs):
    return None


class InvoiceHandlers:
    @staticmethod
    def handle(sender, **kwargs):
        return None


class ShipmentHandlers:
    @staticmethod
    def handle(sender, **kwargs):
        return None


duplicate_names = Signal()
duplicate_names.connect(InvoiceHandlers.handle)
duplicate_names.connect(ShipmentHandlers.handle)


uid_signal = Signal()


def uid_receiver(sender, **kwargs):
    return None


uid_signal.connect(uid_receiver, dispatch_uid="tests.uid_receiver")
