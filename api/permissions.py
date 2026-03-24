from rest_framework import permissions
from django.conf import settings

class APIKeyPermission(permissions.BasePermission):
    def has_permission(self, request, view):
        auth_header = request.META.get('HTTP_AUTHORIZATION', '')
        x_api_key = request.META.get('HTTP_X_API_KEY', '')
        
        # Check standard Bearer Token or X-API-Key header
        if auth_header.startswith('Bearer '):
            token = auth_header.split(' ')[1]
            return token == settings.API_KEY
            
        return x_api_key == settings.API_KEY
