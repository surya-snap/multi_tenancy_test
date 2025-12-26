from django.urls import path
from .views import TicketListView, PriorityListView, StatusListView, ImpactListView

urlpatterns = [
    path('tickets/', TicketListView.as_view(), name='ticket_list'),
    path('priorities/', PriorityListView.as_view(), name='priority_list'),
    path('statuses/', StatusListView.as_view(), name='status_list'),
    path('impacts/', ImpactListView.as_view(), name='impact_list'),
]
