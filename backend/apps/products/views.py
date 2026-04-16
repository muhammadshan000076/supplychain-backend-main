"""
Views for product management.
"""
import qrcode
import io
import base64
from django.core.files.base import ContentFile
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from rest_framework.pagination import PageNumberPagination
from apps.products.models import Product
from apps.products.serializers import ProductSerializer, ProductCreateSerializer, ProductDetailSerializer
from apps.transactions.models import SupplyChainEvent
from apps.users.models import User


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def create_product(request):
    """
    Create a new product (MANUFACTURER only).
    
    POST /api/products/
    {
        "name": "string",
        "batch_number": "string"
    }
    """
    if request.user.role != 'MANUFACTURER':
        return Response(
            {
                'error': 'access_denied',
                'message': 'Only manufacturers can create products.'
            },
            status=status.HTTP_403_FORBIDDEN
        )

    serializer = ProductCreateSerializer(data=request.data)
    if serializer.is_valid():
        try:
            product = Product.objects.create(
                name=serializer.validated_data['name'],
                batch_number=serializer.validated_data['batch_number'],
                manufacturer_id=request.user
            )

            # Generate QR code
            qr = qrcode.QRCode(version=1, box_size=10, border=5)
            qr.add_data(f"{request.build_absolute_uri('/api/products/')}{product.product_id}/verify")
            qr.make(fit=True)
            img = qr.make_image(fill_color="black", back_color="white")

            # Save QR code
            img_io = io.BytesIO()
            img.save(img_io, 'PNG')
            img_io.seek(0)
            img_base64 = base64.b64encode(img_io.read()).decode()
            product.qr_code_url = f"data:image/png;base64,{img_base64}"

            # Create initial supply chain event
            SupplyChainEvent.objects.create(
                product_id=product.product_id,
                updated_by=request.user,
                role=request.user.role,
                location='Manufacturing Facility',
                status='CREATED',
            )

            product.save()

            serializer = ProductSerializer(product)
            return Response(
                {
                    'message': 'Product created successfully',
                    'product': serializer.data
                },
                status=status.HTTP_201_CREATED
            )
        except Exception as e:
            return Response(
                {
                    'error': 'creation_error',
                    'message': str(e)
                },
                status=status.HTTP_400_BAD_REQUEST
            )

    return Response(
        {
            'error': 'validation_error',
            'message': 'Product creation failed',
            'details': serializer.errors
        },
        status=status.HTTP_400_BAD_REQUEST
    )


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_product(request, product_id):
    """
    Get product details.
    
    GET /api/products/{product_id}
    """
    try:
        product = Product.objects.get(product_id=product_id)
        serializer = ProductDetailSerializer(product)
        return Response(
            {
                'message': 'Product retrieved successfully',
                'product': serializer.data
            },
            status=status.HTTP_200_OK
        )
    except Product.DoesNotExist:
        return Response(
            {
                'error': 'not_found',
                'message': 'Product not found.'
            },
            status=status.HTTP_404_NOT_FOUND
        )


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def list_products(request):
    """
    Get all products (paginated).
    
    GET /api/products/
    """
    products = Product.objects.all()

    # Filter by manufacturer if user is a manufacturer
    if request.user.role == 'MANUFACTURER':
        products = products.filter(manufacturer_id=request.user)

    # Pagination
    paginator = PageNumberPagination()
    paginator.page_size = request.query_params.get('per_page', 10)
    paginated_products = paginator.paginate_queryset(products, request)

    serializer = ProductSerializer(paginated_products, many=True)
    return Response(
        {
            'message': 'Products retrieved successfully',
            'products': serializer.data,
            'total': products.count(),
            'page': request.query_params.get('page', 1),
            'per_page': paginator.page_size
        },
        status=status.HTTP_200_OK
    )


@api_view(['GET'])
@permission_classes([AllowAny])
def verify_product(request, product_id):
    """
    Verify product authenticity (PUBLIC).
    
    GET /api/products/{product_id}/verify
    """
    try:
        product = Product.objects.get(product_id=product_id)
        
        # Get supply chain history
        events = SupplyChainEvent.objects.filter(product_id=product_id).order_by('timestamp')
        
        return Response(
            {
                'message': 'Product verification successful',
                'is_authentic': bool(product.blockchain_hash),
                'product_id': product.product_id,
                'name': product.name,
                'manufacturer': product.manufacturer_id.name,
                'blockchain_hash': product.blockchain_hash or 'Pending',
                'created_at': product.created_at,
                'supply_chain_events': len(events)
            },
            status=status.HTTP_200_OK
        )
    except Product.DoesNotExist:
        return Response(
            {
                'error': 'not_found',
                'message': 'Product not found.'
            },
            status=status.HTTP_404_NOT_FOUND
        )
