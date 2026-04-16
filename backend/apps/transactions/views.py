"""
Views for supply chain transactions and reporting.
"""
from datetime import datetime
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from apps.products.models import Product
from apps.transactions.models import SupplyChainEvent
from apps.transactions.serializers import SupplyChainEventSerializer, SupplyChainEventCreateSerializer


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def update_product_status(request, product_id):
    """
    Update product status (DISTRIBUTOR or RETAILER).
    
    POST /api/products/{product_id}/update-status
    {
        "status": "IN_TRANSIT|AT_WAREHOUSE|AT_RETAIL",
        "location": "string",
        "notes": "optional"
    }
    """
    if request.user.role not in ['DISTRIBUTOR', 'RETAILER']:
        return Response(
            {
                'error': 'access_denied',
                'message': 'Only distributors and retailers can update product status.'
            },
            status=status.HTTP_403_FORBIDDEN
        )

    try:
        product = Product.objects.get(product_id=product_id)
    except Product.DoesNotExist:
        return Response(
            {
                'error': 'not_found',
                'message': 'Product not found.'
            },
            status=status.HTTP_404_NOT_FOUND
        )

    serializer = SupplyChainEventCreateSerializer(data=request.data)
    if serializer.is_valid():
        try:
            event = SupplyChainEvent.objects.create(
                product_id=product_id,
                updated_by=request.user,
                role=request.user.role,
                status=serializer.validated_data['status'],
                location=serializer.validated_data['location'],
                notes=serializer.validated_data.get('notes', ''),
            )

            # Return response
            event_serializer = SupplyChainEventSerializer(event)
            return Response(
                {
                    'message': 'Product status updated successfully',
                    'event': event_serializer.data
                },
                status=status.HTTP_201_CREATED
            )
        except Exception as e:
            return Response(
                {
                    'error': 'update_error',
                    'message': str(e)
                },
                status=status.HTTP_400_BAD_REQUEST
            )

    return Response(
        {
            'error': 'validation_error',
            'message': 'Failed to update status',
            'details': serializer.errors
        },
        status=status.HTTP_400_BAD_REQUEST
    )


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_product_history(request, product_id):
    """
    Get supply chain event history for a product.
    
    GET /api/products/{product_id}/history
    """
    try:
        product = Product.objects.get(product_id=product_id)
    except Product.DoesNotExist:
        return Response(
            {
                'error': 'not_found',
                'message': 'Product not found.'
            },
            status=status.HTTP_404_NOT_FOUND
        )

    events = SupplyChainEvent.objects.filter(product_id=product_id).order_by('timestamp')
    serializer = SupplyChainEventSerializer(events, many=True)

    return Response(
        {
            'message': 'Product history retrieved successfully',
            'product_id': product_id,
            'events': serializer.data
        },
        status=status.HTTP_200_OK
    )


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def products_report(request):
    """
    Generate products report (ADMIN only).
    
    GET /api/reports/products?start_date=2024-01-01&end_date=2024-12-31
    """
    if request.user.role != 'ADMIN':
        return Response(
            {
                'error': 'access_denied',
                'message': 'Only admins can access reports.'
            },
            status=status.HTTP_403_FORBIDDEN
        )

    try:
        start_date = request.query_params.get('start_date')
        end_date = request.query_params.get('end_date')

        products = Product.objects.all()

        if start_date:
            start_dt = datetime.fromisoformat(start_date)
            products = products.filter(created_at__gte=start_dt)

        if end_date:
            end_dt = datetime.fromisoformat(end_date)
            products = products.filter(created_at__lte=end_dt)

        product_data = []
        for product in products:
            latest_event = SupplyChainEvent.objects.filter(product_id=product.product_id).order_by('-timestamp').first()
            product_data.append({
                'product_id': product.product_id,
                'name': product.name,
                'status': latest_event.status if latest_event else 'CREATED',
                'current_location': latest_event.location if latest_event else 'Unknown',
                'manufacturer': product.manufacturer_id.name,
            })

        return Response(
            {
                'message': 'Products report generated successfully',
                'total_products': len(product_data),
                'products': product_data,
                'generated_at': datetime.now().isoformat()
            },
            status=status.HTTP_200_OK
        )
    except Exception as e:
        return Response(
            {
                'error': 'report_error',
                'message': str(e)
            },
            status=status.HTTP_400_BAD_REQUEST
        )


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def transactions_report(request):
    """
    Generate transactions report (ADMIN only).
    
    GET /api/reports/transactions?start_date=2024-01-01&end_date=2024-12-31
    """
    if request.user.role != 'ADMIN':
        return Response(
            {
                'error': 'access_denied',
                'message': 'Only admins can access reports.'
            },
            status=status.HTTP_403_FORBIDDEN
        )

    try:
        start_date = request.query_params.get('start_date')
        end_date = request.query_params.get('end_date')

        events = SupplyChainEvent.objects.all()

        if start_date:
            start_dt = datetime.fromisoformat(start_date)
            events = events.filter(timestamp__gte=start_dt)

        if end_date:
            end_dt = datetime.fromisoformat(end_date)
            events = events.filter(timestamp__lte=end_dt)

        transaction_data = []
        for event in events:
            transaction_data.append({
                'product_id': event.product_id,
                'status': event.status,
                'updated_by': event.updated_by.name if event.updated_by else 'Unknown',
                'location': event.location,
                'blockchain_tx_hash': event.blockchain_tx_hash or 'Pending',
                'timestamp': event.timestamp.isoformat()
            })

        return Response(
            {
                'message': 'Transactions report generated successfully',
                'total_transactions': len(transaction_data),
                'transactions': transaction_data,
                'generated_at': datetime.now().isoformat()
            },
            status=status.HTTP_200_OK
        )
    except Exception as e:
        return Response(
            {
                'error': 'report_error',
                'message': str(e)
            },
            status=status.HTTP_400_BAD_REQUEST
        )
