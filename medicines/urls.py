from django.urls import path
from . import views

urlpatterns = [
    path('', views.chat_view, name='chat_view'),
    path('api/chat/', views.chat_api, name='chat_api'),
    path('api/search/', views.search_api, name='search_api'),
]