from common.tenant_context import set_current_user_role_context, set_current_tenant
import logging
from apps.users.models import Tenant
class AdminContextMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.path.startswith("/admin"):
            logging.error(f"Admin request: {request.path}")
            set_current_user_role_context('Admin')
        else:
            set_current_user_role_context('User')
        response = self.get_response(request)
        return response


class CurrentTenantMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.path.startswith("/admin"):
            logging.error(f"Admin request: {request.path}")
            set_current_user_role_context('Admin')
        else:
            logging.error(f"User request: {request.GET.get('tenant')}")
            set_current_tenant(Tenant.objects.get(name=request.GET.get("tenant")).id)
        response = self.get_response(request)
        return response