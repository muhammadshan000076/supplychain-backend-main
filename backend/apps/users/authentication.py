"""
JWT Authentication for supply chain API.
"""
import jwt
from datetime import datetime, timedelta
from django.conf import settings
from rest_framework.authentication import BaseAuthentication
from rest_framework.exceptions import AuthenticationFailed
from apps.users.models import User


class JWTAuthentication(BaseAuthentication):
    """
    Custom JWT authentication class.
    """
    
    @staticmethod
    def generate_token(user_id, user_email, user_role):
        """Generate JWT token."""
        payload = {
            'user_id': str(user_id),
            'email': user_email,
            'role': user_role,
            'exp': datetime.utcnow() + timedelta(hours=settings.JWT_EXPIRATION_HOURS),
            'iat': datetime.utcnow(),
        }
        token = jwt.encode(payload, settings.JWT_SECRET_KEY, algorithm='HS256')
        return token

    def authenticate(self, request):
        """Authenticate request using JWT token."""
        auth_header = request.META.get('HTTP_AUTHORIZATION')
        
        if not auth_header:
            return None
        
        try:
            auth_type, token = auth_header.split()
            if auth_type.lower() != 'bearer':
                raise AuthenticationFailed('Invalid authorization header type.')
        except ValueError:
            raise AuthenticationFailed('Invalid authorization header format.')
        
        try:
            payload = jwt.decode(token, settings.JWT_SECRET_KEY, algorithms=['HS256'])
        except jwt.ExpiredSignatureError:
            raise AuthenticationFailed('Token has expired.')
        except jwt.InvalidTokenError:
            raise AuthenticationFailed('Invalid token.')
        
        try:
            user = User.objects.get(_id=payload['user_id'])
        except User.DoesNotExist:
            raise AuthenticationFailed('User not found.')
        
        if not user.is_active:
            raise AuthenticationFailed('User is inactive.')
        
        return (user, token)
