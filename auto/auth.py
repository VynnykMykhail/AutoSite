import jwt
from django.conf import settings

from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework.exceptions import AuthenticationFailed

from rest_framework.authentication import BaseAuthentication

from rest_framework import permissions
from .models import User

from django.contrib.auth.base_user import BaseUserManager



class CookieJWTAuthentication(BaseAuthentication):
    def authenticate(self, request):
        payload=None
        token=request.COOKIES.get("access_token")
        if not token:
            return None
        try:
            payload = jwt.decode(token, settings.SECRET_KEY, algorithms=['HS256'])
        except jwt.ExpiredSignatureError:
            raise AuthenticationFailed('Срок действия токена истек')
        except jwt.InvalidTokenError:
            raise AuthenticationFailed('Неверный токен')
        user = User.objects.filter(id=payload.get('user_id')).first()
        if user is None:
            raise AuthenticationFailed('User not found')
        return (user, token)


from rest_framework import permissions

class IsAdmin(permissions.BasePermission):

    message="Only admin staff allowed"
    def has_permission(self, request, view):
        if request.user.role.name=="admin" or request.user.role.name=="superadmin":
            return True

        return False
