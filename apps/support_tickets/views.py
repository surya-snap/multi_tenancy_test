from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.utils.decorators import method_decorator
from django.views import View
from .models import SupportTicket, TicketPriority, TicketStatus, TicketImpact


@method_decorator(login_required, name='dispatch')
class TicketListView(View):
    def get(self, request):
        tenant = request.GET.get('tenant')
        tickets = SupportTicket.objects.all()
        context = {
            'tickets': tickets,
            'tenant': tenant,
        }
        return render(request, 'support_tickets/ticket_list.html', context)


@method_decorator(login_required, name='dispatch')
class PriorityListView(View):
    def get(self, request):
        tenant = request.GET.get('tenant')
        priorities = TicketPriority.objects.all()
        context = {
            'priorities': priorities,
            'tenant': tenant,
        }
        return render(request, 'support_tickets/priority_list.html', context)


@method_decorator(login_required, name='dispatch')
class StatusListView(View):
    def get(self, request):
        tenant = request.GET.get('tenant')
        statuses = TicketStatus.objects.all()
        context = {
            'statuses': statuses,
            'tenant': tenant,
        }
        return render(request, 'support_tickets/status_list.html', context)


@method_decorator(login_required, name='dispatch')
class ImpactListView(View):
    def get(self, request):
        tenant = request.GET.get('tenant')
        impacts = TicketImpact.objects.all()
        context = {
            'impacts': impacts,
            'tenant': tenant,
        }
        return render(request, 'support_tickets/impact_list.html', context)
