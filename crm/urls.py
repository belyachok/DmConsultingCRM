from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('deals/', views.deal_list, name='deal_list'),
    path('deals/<int:pk>/', views.deal_detail, name='deal_detail'),
    path('deals/create/', views.deal_create, name='deal_create'),
    path('deals/<int:pk>/edit/', views.deal_edit, name='deal_edit'),
    path('deals/<int:pk>/change-status/', views.change_deal_status, name='change_deal_status'),
    path('clients/', views.client_list, name='client_list'),
    path('clients/create/', views.client_create, name='client_create'),
    path('clients/<int:pk>/edit/', views.client_edit, name='client_edit'),
    path('tasks/create/', views.task_create, name='task_create'),
    path('tasks/create/<int:deal_id>/', views.task_create, name='task_create_for_deal'),
    path('offers/generate/<int:deal_id>/', views.generate_commercial_offer, name='generate_offer'),
    path('reports/funnel/', views.report_funnel, name='report_funnel'),
]