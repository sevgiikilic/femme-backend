from django.urls import path
from . import views

urlpatterns = [
    path('request-pin/', views.request_pin, name='request_pin'),
    path('verify-pin/', views.verify_pin, name='verify_pin'),
    path('refresh/', views.refresh_token, name='refresh_token'),
    path('logout/', views.logout, name='logout'),
    path('me/', views.me, name='me'),
]
