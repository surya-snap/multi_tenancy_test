from django.db.models import QuerySet
from common.tenant_context import get_current_tenant
from uuid import UUID

class TenantQuerySet(QuerySet):
    def for_current_tenant(self) -> QuerySet:
        tenant_id = get_current_tenant()
        if not tenant_id:
            raise ValueError("Tenant ID is not present while filtering models")
        return self.filter(tenant_id=tenant_id)