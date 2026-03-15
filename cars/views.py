"""cars/views.py"""
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from .models import CarNumber, SearchLog
from .serializers import CarNumberSerializer, CarSearchResultSerializer


class CarListCreateView(APIView):
    """GET/POST /api/cars/"""
    permission_classes = [IsAuthenticated]

    def get(self, request):
        cars = request.user.cars.all()
        return Response(CarNumberSerializer(cars, many=True, context={'request': request}).data)

    def post(self, request):
        plate = request.data.get('plate_number', '').strip().upper()
        if not plate:
            return Response({'error': 'Car number required.'}, status=400)
        if request.user.cars.count() >= 5:
            return Response({'error': 'Maximum 5 cars allowed per user.'}, status=400)
        if CarNumber.objects.filter(plate_number=plate).exists():
            return Response({'error': 'This car number is already registered.'}, status=400)

        car = CarNumber.objects.create(user=request.user, plate_number=plate)
        return Response(CarNumberSerializer(car, context={'request': request}).data, status=201)


class CarDetailView(APIView):
    """DELETE /api/cars/<id>/"""
    permission_classes = [IsAuthenticated]

    def delete(self, request, pk):
        try:
            car = CarNumber.objects.get(id=pk, user=request.user)
        except CarNumber.DoesNotExist:
            return Response({'error': 'Not found.'}, status=404)
        car.delete()
        return Response({'message': 'Car removed.'})


class SearchCarView(APIView):
    """GET /api/cars/search/?q=1234&type=digit"""
    permission_classes = [IsAuthenticated]

    def get(self, request):
        q           = request.query_params.get('q', '').strip().upper()
        search_type = request.query_params.get('type', 'digit')

        if not q:
            return Response({'error': 'Query required.'}, status=400)

        if search_type == 'qr':
            cars = CarNumber.objects.filter(qr_code_data=q).select_related('user')
        else:
            # Search by last 4 digits
            if len(q) < 2:
                return Response({'error': 'Enter at least 2 digits.'}, status=400)
            suffix = q.replace(' ', '')[-4:]
            cars = CarNumber.objects.filter(
                plate_suffix__icontains=suffix
            ).select_related('user')

        # Exclude cars of the searcher (don't show own cars)
        cars = cars.exclude(user=request.user)

        found = cars.exists()
        SearchLog.objects.create(
            searched_by=request.user,
            query_text=q,
            search_type=search_type,
            result_found=found
        )

        if not found:
            return Response({'found': False, 'results': [], 'message': 'No car found with these digits.'})

        return Response({
            'found':   True,
            'results': CarSearchResultSerializer(cars[:10], many=True).data
        })


class SearchByQRView(APIView):
    """GET /api/cars/search-qr/?q=C4D:MH12AB3456"""
    permission_classes = [IsAuthenticated]

    def get(self, request):
        qr_data = request.query_params.get('q', '').strip()
        if not qr_data:
            return Response({'error': 'QR data required.'}, status=400)

        cars = CarNumber.objects.filter(
            qr_code_data=qr_data
        ).select_related('user')

        found = cars.exists()
        SearchLog.objects.create(
            searched_by=request.user,
            query_text=qr_data,
            search_type='qr',
            result_found=found
        )

        if not found:
            return Response({'found': False, 'results': [], 'message': 'QR code not recognized.'})

        return Response({
            'found':   True,
            'results': CarSearchResultSerializer(cars[:5], many=True).data
        })
