
from django.urls import path
from . import views

urlpatterns = [
    path('create/', views.create_shift, name='create_shift'),
    path('edit/<int:shift_id>/', views.edit_shift, name='edit_shift'),
    path('delete/<int:shift_id>/', views.delete_shift, name='delete_shift'),
    path('list/', views.shift_list, name='shift_list'),
    path('signup/<int:shift_id>/', views.signup_for_shift, name='signup_for_shift'),
    path('my-shifts/', views.my_shifts, name='my_shifts'),
    path('cancel/<int:signup_id>/', views.cancel_signup, name='cancel_signup'),
]
