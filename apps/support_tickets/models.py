from django.db import models
from apps.users.models import TenantAwareModel
# Create your models here.
class TicketPriority(TenantAwareModel):
    name = models.CharField(max_length=255)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

class TicketImpact(TenantAwareModel):
    name = models.CharField(max_length=255)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

class TicketStatus(TenantAwareModel):
    name = models.CharField(max_length=255)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)


class SupportTicket(TenantAwareModel):
    title = models.CharField(max_length=255)
    description = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    priority = models.ForeignKey(TicketPriority, on_delete=models.CASCADE)
    impact = models.ForeignKey(TicketImpact, on_delete=models.CASCADE)
    status = models.ForeignKey(TicketStatus, on_delete=models.CASCADE)