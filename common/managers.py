from django.db import models
from common.querysets import TenantQuerySet
from common.tenant_context import get_current_tenant, get_current_user_role_context
class TenantManager(models.Manager):
    def get_queryset(self):
        qs  = TenantQuerySet(self.model, using=self._db)
        
        if get_current_user_role_context() == 'Admin':
            return super().get_queryset()
        tenant_id = get_current_tenant()
        if not tenant_id:
            raise ValueError("Tenant ID is not present while filtering models")
        return qs.for_current_tenant()



class UnscopedManager(models.Manager):
    def get_queryset(self):
        return super().get_queryset()