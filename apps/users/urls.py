from django.urls import path
from django.contrib.auth.views import LogoutView
from .views import UserLoginView, HomeView, ImportDataView

urlpatterns = [
    path('', HomeView.as_view(), name='home'),
    path('login/', UserLoginView.as_view(), name='login'),
    path('logout/', LogoutView.as_view(), name='logout'),
    path('import-data/', ImportDataView.as_view(), name='import_data'),
]
