from django.urls import path
from . import views

app_name = 'cmms'

urlpatterns = [
    # Web views
    path('', views.home, name='home'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('equipment/', views.equipment_list, name='equipment_list'),
    path('equipment/<int:equipment_id>/', views.equipment_detail, name='equipment_detail'),
    path('work-orders/', views.work_order_list, name='work_order_list'),
    path('work-orders/<int:work_order_id>/', views.work_order_detail, name='work_order_detail'),
    path('spare-parts/', views.spare_parts_list, name='spare_parts_list'),
]
