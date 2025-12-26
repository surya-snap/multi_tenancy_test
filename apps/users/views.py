from django.shortcuts import render, redirect
from django.contrib.auth.views import LoginView, LogoutView
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils.decorators import method_decorator
from django.views import View
from apps.support_tickets.services.importer import ImporterService
from apps.support_tickets.models import SupportTicket
from apps.users.models import User

class UserLoginView(LoginView):
    template_name = 'users/login.html'
    redirect_authenticated_user = True


@method_decorator(login_required, name='dispatch')
class HomeView(View):
    def get(self, request):
        context = {
            'ticket_count': SupportTicket.objects.count() if hasattr(SupportTicket.objects, 'count') else 0,
            'user_count': User.objects.count() if hasattr(User.objects, 'count') else 1,
        }
        return render(request, 'users/home.html', context)


@method_decorator(login_required, name='dispatch')
class ImportDataView(View):
    def post(self, request):
        tenant = request.GET.get('tenant', '')
        try:
            result = ImporterService.import_dummy_data()
            if result.get('success'):
                messages.success(request, f"Successfully imported {result.get('count', 0)} support tickets!")
            else:
                messages.error(request, f"Import failed: {result.get('error', 'Unknown error')}")
        except Exception as e:
            messages.error(request, f"Import failed: {str(e)}")
        
        # Redirect back to home with tenant parameter
        if tenant:
            return redirect(f'/?tenant={tenant}')
        return redirect('home')
