"""
Views for user authentication and management.
"""
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from apps.users.models import User
from apps.users.serializers import RegisterSerializer, LoginSerializer, UserSerializer, ProfileSerializer
from apps.users.authentication import JWTAuthentication


@api_view(['POST'])
@permission_classes([AllowAny])
def register(request):
    """
    Register a new user.
    
    POST /api/auth/register
    {
        "name": "string",
        "email": "string",
        "password": "string",
        "confirm_password": "string",
        "role": "CUSTOMER|RETAILER|DISTRIBUTOR|MANUFACTURER|ADMIN"
    }
    """
    serializer = RegisterSerializer(data=request.data)
    if serializer.is_valid():
        user = serializer.save()
        user_serializer = UserSerializer(user)
        return Response(
            {
                'message': 'User registered successfully',
                'user': user_serializer.data
            },
            status=status.HTTP_201_CREATED
        )
    return Response(
        {
            'error': 'validation_error',
            'message': 'Registration failed',
            'details': serializer.errors
        },
        status=status.HTTP_400_BAD_REQUEST
    )


@api_view(['POST'])
@permission_classes([AllowAny])
def login(request):
    """
    Login user and get JWT token.
    
    POST /api/auth/login
    {
        "email": "string",
        "password": "string"
    }
    """
    serializer = LoginSerializer(data=request.data)
    if serializer.is_valid():
        user = serializer.validated_data['user']
        token = JWTAuthentication.generate_token(user._id, user.email, user.role)
        user_data = UserSerializer(user).data
        
        return Response(
            {
                'message': 'Login successful',
                'access_token': token,
                'user': user_data
            },
            status=status.HTTP_200_OK
        )
    
    return Response(
        {
            'error': 'authentication_failed',
            'message': 'Invalid credentials',
            'details': serializer.errors
        },
        status=status.HTTP_401_UNAUTHORIZED
    )


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def profile(request):
    """
    Get authenticated user profile.
    
    GET /api/auth/profile
    Headers: Authorization: Bearer <token>
    """
    user = request.user
    serializer = ProfileSerializer(user)
    return Response(
        {
            'message': 'Profile retrieved successfully',
            'user': serializer.data
        },
        status=status.HTTP_200_OK
    )
