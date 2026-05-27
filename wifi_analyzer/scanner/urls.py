from django.urls import path
from scanner import views  # assuming your app is named 'scanner'
from django.shortcuts import redirect

def home_redirect(request):
    # Redirect root URL to user login or admin login as you prefer
    return redirect('login')  # or 'admin_login'

urlpatterns = [
    path('', home_redirect, name='home'),

    path('admindashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('admin-login/', views.admin_login, name='admin_login'),
    path('admin-logout/', views.admin_logout, name='admin_logout'),

    path('login/', views.user_login, name='login'),
    path('register/', views.register, name='register'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('logout/', views.logout_view, name='logout'),

    path('download-users/', views.download_users, name='download_users'),

    path('api/wifi-networks/', views.wifi_networks_api, name='wifi_networks_api'),
     path('arju/', views.display_images, name='display_images'),

]
