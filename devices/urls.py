from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('add-device/', views.add_device, name='add_device'),
    path('ajax/load-lantai/', views.load_lantai, name='ajax_load_lantai'),
    path('ajax/load-group/', views.load_group, name='ajax_load_group'),
    path('device/<int:pk>/view/', views.device_view, name='device_view'),
    path('device/<int:pk>/edit/', views.device_edit, name='device_edit'),
    


]
