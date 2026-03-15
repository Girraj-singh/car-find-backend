"""accounts/views/user_views.py - Updated: no Block/Flat FK"""
from rest_framework import status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from ..models import User, MobileNumber
from ..serializers import (
    UserProfileSerializer, UpdateProfileSerializer, MobileNumberSerializer
)


class ProfileView(APIView):
    """GET/PUT /api/users/profile/"""
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response(UserProfileSerializer(request.user).data)

    def put(self, request):
        ser = UpdateProfileSerializer(request.user, data=request.data, partial=True)
        if not ser.is_valid():
            return Response(ser.errors, status=400)
        ser.save()
        return Response(UserProfileSerializer(request.user).data)


class MobileListCreateView(APIView):
    """GET/POST /api/users/mobiles/"""
    permission_classes = [IsAuthenticated]

    def get(self, request):
        mobiles = request.user.mobiles.all()
        return Response(MobileNumberSerializer(mobiles, many=True).data)

    def post(self, request):
        count = request.user.mobiles.count()
        if count >= 3:
            return Response({'error': 'Maximum 3 mobile numbers allowed.'}, status=400)
        number = request.data.get('number', '').strip()
        if not number:
            return Response({'error': 'Mobile number required.'}, status=400)
        if MobileNumber.objects.filter(user=request.user, number=number).exists():
            return Response({'error': 'This number is already added.'}, status=400)
        mobile = MobileNumber.objects.create(user=request.user, number=number)
        return Response(MobileNumberSerializer(mobile).data, status=201)


class MobileDetailView(APIView):
    """DELETE/PATCH /api/users/mobiles/<id>/"""
    permission_classes = [IsAuthenticated]

    def delete(self, request, pk):
        try:
            mobile = MobileNumber.objects.get(id=pk, user=request.user)
        except MobileNumber.DoesNotExist:
            return Response({'error': 'Not found.'}, status=404)
        if request.user.mobiles.count() <= 1:
            return Response({'error': 'At least one mobile number is required.'}, status=400)
        mobile.delete()
        return Response({'message': 'Mobile removed.'})

    def patch(self, request, pk):
        try:
            mobile = MobileNumber.objects.get(id=pk, user=request.user)
        except MobileNumber.DoesNotExist:
            return Response({'error': 'Not found.'}, status=404)
        MobileNumber.objects.filter(user=request.user).update(is_primary=False)
        mobile.is_primary = True
        mobile.save()
        return Response({'message': 'Set as primary.'})


class ChangePasswordView(APIView):
    """POST /api/users/change-password/"""
    permission_classes = [IsAuthenticated]

    def post(self, request):
        old_pass = request.data.get('old_password', '')
        new_pass = request.data.get('new_password', '')
        if not request.user.check_password(old_pass):
            return Response({'error': 'Current password is incorrect.'}, status=400)
        if len(new_pass) < 8:
            return Response({'error': 'Password must be at least 8 characters.'}, status=400)
        request.user.set_password(new_pass)
        request.user.save()
        return Response({'message': 'Password changed successfully.'})
