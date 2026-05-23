from django.urls import path
from . import views

app_name = 'rotation'

urlpatterns = [
    path('', views.index, name='index'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('go/<str:group_name>/', views.rotation_view, name='rotate'),
    path('api/next/<str:group_name>/', views.api_get_next_url, name='api_next'),
    path('api/stats/<str:group_name>/', views.api_get_stats, name='api_stats'),
    path('api/add-url/', views.api_add_url, name='api_add_url'),
    path('api/update-url/<int:url_id>/', views.api_update_url_status, name='api_update_url'),
]