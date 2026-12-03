
from django.urls import path
from . import views

urlpatterns = [
    path('', views.audit_history, name='audit_history'),
]
