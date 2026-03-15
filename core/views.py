"""core/views.py - Admin Panel APIs (updated for text block/flat)"""
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.utils import timezone
from datetime import timedelta
from accounts.models import User
from accounts.serializers import AdminUserSerializer
from cars.models import CarNumber, SearchLog
from cars.serializers import SearchLogSerializer


class IsAdmin(IsAuthenticated):
    def has_permission(self, request, view):
        return super().has_permission(request, view) and request.user.role == 'admin'


class AdminStatsView(APIView):
    permission_classes = [IsAdmin]

    def get(self, request):
        today = timezone.now().date()
        return Response({
            'total_users':    User.objects.filter(role='user').count(),
            'active_users':   User.objects.filter(role='user', is_active=True).count(),
            'blocked_users':  User.objects.filter(role='user', is_active=False).count(),
            'total_cars':     CarNumber.objects.count(),
            'searches_today': SearchLog.objects.filter(searched_at__date=today).count(),
            'new_users_week': User.objects.filter(
                date_joined__gte=timezone.now() - timedelta(days=7)
            ).count(),
        })


class AdminUserListView(APIView):
    permission_classes = [IsAdmin]

    def get(self, request):
        qs = User.objects.filter(role='user').prefetch_related('mobiles', 'cars')
        search = request.query_params.get('search', '')
        status_filter = request.query_params.get('status', '')
        if search:
            qs = qs.filter(full_name__icontains=search) | User.objects.filter(
                role='user', email__icontains=search
            )
        if status_filter == 'active':
            qs = qs.filter(is_active=True)
        elif status_filter == 'blocked':
            qs = qs.filter(is_active=False)
        qs = qs.distinct().order_by('-date_joined')
        return Response(AdminUserSerializer(qs, many=True).data)


class AdminUserDetailView(APIView):
    permission_classes = [IsAdmin]

    def get_user(self, pk):
        try:
            return User.objects.prefetch_related('mobiles', 'cars').get(id=pk, role='user')
        except User.DoesNotExist:
            return None

    def get(self, request, pk):
        user = self.get_user(pk)
        if not user:
            return Response({'error': 'User not found.'}, status=404)
        return Response(AdminUserSerializer(user).data)

    def patch(self, request, pk):
        user = self.get_user(pk)
        if not user:
            return Response({'error': 'User not found.'}, status=404)
        allowed = ['full_name', 'block_name', 'flat_number', 'is_active']
        for key, val in request.data.items():
            if key in allowed:
                setattr(user, key, val)
        user.save()
        return Response(AdminUserSerializer(user).data)

    def delete(self, request, pk):
        user = self.get_user(pk)
        if not user:
            return Response({'error': 'User not found.'}, status=404)
        name = user.full_name
        user.delete()
        return Response({'message': f'User {name} deleted.'})


class AdminSuspendUserView(APIView):
    permission_classes = [IsAdmin]

    def post(self, request, pk):
        try:
            user = User.objects.get(id=pk, role='user')
        except User.DoesNotExist:
            return Response({'error': 'User not found.'}, status=404)
        user.is_active = False
        user.save()
        return Response({'message': f'{user.full_name} has been suspended.'})


class AdminActivateUserView(APIView):
    permission_classes = [IsAdmin]

    def post(self, request, pk):
        try:
            user = User.objects.get(id=pk, role='user')
        except User.DoesNotExist:
            return Response({'error': 'User not found.'}, status=404)
        user.is_active = True
        user.save()
        return Response({'message': f'{user.full_name} has been activated.'})


class AdminCarListView(APIView):
    permission_classes = [IsAdmin]

    def get(self, request):
        search = request.query_params.get('search', '')
        qs = CarNumber.objects.select_related('user').all()
        if search:
            qs = qs.filter(plate_number__icontains=search)
        return Response([{
            'id':           c.id,
            'plate_number': c.plate_number,
            'plate_suffix': c.plate_suffix,
            'owner_name':   c.user.full_name,
            'owner_email':  c.user.email,
            'owner_block':  c.user.block_name,
            'owner_flat':   c.user.flat_number,
            'owner_active': c.user.is_active,
            'created_at':   c.created_at,
        } for c in qs[:100]])

    def delete(self, request, pk):
        try:
            car = CarNumber.objects.get(id=pk)
        except CarNumber.DoesNotExist:
            return Response({'error': 'Not found.'}, status=404)
        car.delete()
        return Response({'message': 'Car removed.'})


class AdminLogsView(APIView):
    permission_classes = [IsAdmin]

    def get(self, request):
        qs = SearchLog.objects.select_related('searched_by').order_by('-searched_at')[:200]
        return Response(SearchLogSerializer(qs, many=True).data)
