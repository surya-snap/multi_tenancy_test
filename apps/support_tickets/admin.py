from django.contrib import admin
from .models import TicketPriority, TicketImpact, TicketStatus, SupportTicket
from apps.users.admin import BaseUnscopedAdmin

@admin.register(TicketPriority)
class TicketPriorityAdmin(BaseUnscopedAdmin):
    pass


@admin.register(TicketImpact)
class TicketImpactAdmin(BaseUnscopedAdmin):
    pass


@admin.register(TicketStatus)
class TicketStatusAdmin(BaseUnscopedAdmin):
    pass


@admin.register(SupportTicket)
class SupportTicketAdmin(BaseUnscopedAdmin):
    pass
