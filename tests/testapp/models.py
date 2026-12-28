from django.db import models


class Order(models.Model):
    reference = models.CharField(max_length=32)

    class Meta:
        app_label = "testapp"
