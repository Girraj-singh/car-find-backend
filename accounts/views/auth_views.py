"""accounts/views/auth_views.py"""
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.conf import settings
from rest_framework import status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from rest_framework_simplejwt.tokens import RefreshToken
from ..models import OTPToken, User
from ..serializers import (
    SendOTPSerializer, VerifyOTPSerializer,
    RegisterSerializer, LoginSerializer
)


def get_tokens(user):
    refresh = RefreshToken.for_user(user)
    refresh['role'] = user.role
    refresh['name'] = user.full_name
    return {
        'access':  str(refresh.access_token),
        'refresh': str(refresh),
    }


class SendOTPView(APIView):
    """POST /api/auth/send-otp/"""
    permission_classes = [AllowAny]

    def post(self, request):
        ser = SendOTPSerializer(data=request.data)
        if not ser.is_valid():
            return Response(ser.errors, status=status.HTTP_400_BAD_REQUEST)

        email = ser.validated_data['email']
        token = OTPToken.create_for_email(email)

        # Send OTP email
        try:
            send_mail(
                subject='Your C4D OTP Code',
                message=f'Your OTP is: {token.otp_code}\nValid for 10 minutes.',
                html_message=f"""
                <div style="font-family:sans-serif;max-width:480px;margin:auto;
                     background:#0d1117;color:#e6edf3;padding:32px;border-radius:16px;">
                  <div style="text-align:center;margin-bottom:24px;">
                    <div style="font-size:2.5rem;">🚗</div>
                    <h2 style="color:#2dd4bf;margin:8px 0 4px;font-size:1.4rem;">C4D – Car Finder</h2>
                    <p style="color:#8b949e;font-size:.9rem;">Society Car Management</p>
                  </div>
                  <div style="background:#1c2333;border:1px solid #30363d;
                       border-radius:12px;padding:24px;text-align:center;">
                    <p style="color:#8b949e;margin-bottom:12px;font-size:.9rem;">Your One-Time Password</p>
                    <div style="font-size:2.5rem;font-weight:800;letter-spacing:.3em;
                         color:#2dd4bf;background:#0a3040;padding:16px;
                         border-radius:10px;display:inline-block;">{token.otp_code}</div>
                    <p style="color:#8b949e;font-size:.8rem;margin-top:12px;">
                      Valid for <strong style="color:#fbbf24;">10 minutes</strong> only
                    </p>
                  </div>
                  <p style="color:#6e7681;font-size:.75rem;text-align:center;margin-top:20px;">
                    If you didn't request this, please ignore this email.
                  </p>
                </div>
                """,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[email],
                fail_silently=False,
            )
        except Exception as e:
            # In dev, print OTP to console
            print(f"\n🔐 OTP for {email}: {token.otp_code}\n")

        return Response({'message': 'OTP sent successfully', 'email': email}, status=200)


class VerifyOTPView(APIView):
    """POST /api/auth/verify-otp/"""
    permission_classes = [AllowAny]

    def post(self, request):
        ser = VerifyOTPSerializer(data=request.data)
        if not ser.is_valid():
            return Response(ser.errors, status=400)

        token = ser.validated_data['token']
        token.is_used = True
        token.save()

        return Response({'message': 'OTP verified', 'email': ser.validated_data['email']})


class RegisterView(APIView):
    """POST /api/auth/register/"""
    permission_classes = [AllowAny]

    def post(self, request):
        ser = RegisterSerializer(data=request.data)
        if not ser.is_valid():
            return Response(ser.errors, status=400)

        user = ser.save()
        tokens = get_tokens(user)

        return Response({
            'message': 'Registration successful!',
            'user': {
                'id':       user.id,
                'email':    user.email,
                'name':     user.full_name,
                'role':     user.role,
                # 'block':    user.block.name if user.block else '',
                # 'flat':     user.flat.flat_number if user.flat else '',
                'block': user.block_name,
                'flat_number': user.flat_number,
            },
            **tokens
        }, status=201)


class LoginView(APIView):
    """POST /api/auth/login/"""
    permission_classes = [AllowAny]

    def post(self, request):
        ser = LoginSerializer(data=request.data)
        if not ser.is_valid():
            return Response(ser.errors, status=400)

        user = ser.validated_data['user']
        tokens = get_tokens(user)

        return Response({
            'message': 'Login successful',
            'user': {
                'id':    user.id,
                'email': user.email,
                'name':  user.full_name,
                'role':  user.role,
                # 'block': user.block.name if user.block else '',
                # 'flat':  user.flat.flat_number if user.flat else '',
                'block': user.block_name,
                'flat_number': user.flat_number,
            },
            **tokens
        })


class LogoutView(APIView):
    """POST /api/auth/logout/"""

    def post(self, request):
        try:
            token = RefreshToken(request.data.get('refresh'))
            token.blacklist()
        except Exception:
            pass
        return Response({'message': 'Logged out successfully'})


class ResendOTPView(APIView):
    """POST /api/auth/resend-otp/"""
    permission_classes = [AllowAny]

    def post(self, request):
        email = request.data.get('email', '').lower().strip()
        if not email:
            return Response({'error': 'Email required'}, status=400)

        token = OTPToken.create_for_email(email)
        print(f"\n🔐 Resent OTP for {email}: {token.otp_code}\n")

        try:
            send_mail(
                subject='Your C4D OTP Code (Resent)',
                message=f'Your new OTP is: {token.otp_code}\nValid for 10 minutes.',
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[email],
                fail_silently=True,
            )
        except Exception:
            pass

        return Response({'message': 'OTP resent'})
