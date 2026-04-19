from django.urls import path
from django.contrib.auth import views as auth_views
from .views import *

urlpatterns = [
    path('', home, name='home'),

    path('dashboard/', user_dashboard, name='user_dashboard'),

    path('register/', register_view, name='register'),
    path('login/', auth_views.LoginView.as_view(template_name='login.html'), name='login'),
    path('logout/', logout_view, name='logout'),

    path('history/', history_view, name='history'),
    path('export-excel/', export_excel, name='export_excel'),

    path('view/<int:pk>/', detail_record, name='detail_record'),
    path('edit/<int:pk>/', edit_record, name='edit_record'),
    path('delete/<int:pk>/', delete_record, name='delete_record'),
    path('download/<int:pk>/', download_pdf, name='download_pdf'),

    path('admin-dashboard/', admin_dashboard, name='admin_dashboard'),
    path('admin-records/', admin_records, name='admin_records'),
]