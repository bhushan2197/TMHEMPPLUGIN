# usersync/urls.py
from django.urls import path
from .views import user_sync_webhook,user_sync_webhookget

urlpatterns = [
    path("employee/", user_sync_webhook, name="user-sync-webhook"),
    path("employee/<str:username>/", user_sync_webhookget, name="user-sync-webhookget")
]
