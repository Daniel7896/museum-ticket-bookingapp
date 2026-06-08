from django.db import models

class TenantAwareManager(models.Manager):
    """
    A custom manager that filters all queries by the current tenant (museum).
    Requires the model to have a `museum` ForeignKey.
    """
    def get_queryset(self):
        # By default, we DO NOT filter here because Django managers don't have
        # access to the `request` object. We enforce filtering in the Views/APIs.
        # This manager exists as a placeholder for advanced thread-local tenant tracking if needed.
        return super().get_queryset()


class TenantAwareModelMixin(models.Model):
    """
    An abstract model mixin that ensures every model has a `museum` ForeignKey
    and uses the TenantAwareManager.
    """
    museum = models.ForeignKey(
        'core.MuseumTenant', 
        on_delete=models.CASCADE, 
        null=True, 
        blank=True
    )

    objects = TenantAwareManager()

    class Meta:
        abstract = True
