from django.contrib import admin
from .models import Tenant, User, Subscription, Plan
# Register your models here.

class BaseUnscopedAdmin(admin.ModelAdmin):
    def get_queryset(self, request):
        return self.model.unscoped_objects.all()


@admin.register(Tenant)
class TenantAdmin(admin.ModelAdmin):
    pass


@admin.register(User)
class UserAdmin(BaseUnscopedAdmin):
    pass


@admin.register(Subscription)
class SubscriptionAdmin(BaseUnscopedAdmin):
    pass


@admin.register(Plan)
class PlanAdmin(admin.ModelAdmin):
    pass