from django.urls import path
from django.contrib.auth import views as auth_views
from .views import home, register_view, logout_view, history_view

urlpatterns = [
    path('', home, name='home'),

    path('register/', register_view, name='register'),

    path('login/', auth_views.LoginView.as_view(
        template_name='login.html'
    ), name='login'),

    path('logout/', logout_view, name='logout'),

    path('history/', history_view, name='history'),
]