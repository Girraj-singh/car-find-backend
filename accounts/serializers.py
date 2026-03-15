"""accounts/serializers.py - Updated with text-based block/flat"""
from rest_framework import serializers
from django.contrib.auth import authenticate
from .models import User, MobileNumber, OTPToken


class MobileNumberSerializer(serializers.ModelSerializer):
    class Meta:
        model  = MobileNumber
        fields = ['id', 'number', 'is_primary']


# ── Send OTP ──────────────────────────────────────────────
class SendOTPSerializer(serializers.Serializer):
    email = serializers.EmailField()

    def validate_email(self, value):
        value = value.lower().strip()
        if User.objects.filter(email=value).exists():
            raise serializers.ValidationError("This email is already registered.")
        return value


# ── Verify OTP ────────────────────────────────────────────
class VerifyOTPSerializer(serializers.Serializer):
    email    = serializers.EmailField()
    otp_code = serializers.CharField(max_length=6, min_length=6)

    def validate(self, data):
        email = data['email'].lower().strip()
        otp   = data['otp_code']
        token = OTPToken.objects.filter(
            email=email, otp_code=otp, is_used=False
        ).order_by('-created_at').first()

        if not token:
            raise serializers.ValidationError("Invalid OTP.")
        if not token.is_valid:
            raise serializers.ValidationError("OTP has expired. Please request a new one.")
        data['token'] = token
        return data


# ── Register ──────────────────────────────────────────────
class RegisterSerializer(serializers.Serializer):
    email       = serializers.EmailField()
    full_name   = serializers.CharField(max_length=150)
    block_name  = serializers.CharField(max_length=50, required=False, default='', allow_blank=True)
    flat_number = serializers.CharField(max_length=30, required=False, default='', allow_blank=True)
    password    = serializers.CharField(min_length=8, write_only=True)
    mobiles     = serializers.ListField(
        child=serializers.CharField(max_length=15), min_length=1, max_length=3
    )
    car_numbers = serializers.ListField(
        child=serializers.CharField(max_length=20), required=False, default=[]
    )

    def validate_email(self, v):
        if User.objects.filter(email=v.lower()).exists():
            raise serializers.ValidationError("Email already registered.")
        return v.lower()

    def create(self, validated_data):
        from cars.models import CarNumber
        mobiles     = validated_data.pop('mobiles')
        car_numbers = validated_data.pop('car_numbers', [])
        password    = validated_data.pop('password')

        user = User.objects.create_user(password=password, **validated_data)

        for i, num in enumerate(mobiles):
            MobileNumber.objects.create(user=user, number=num, is_primary=(i == 0))

        for plate in car_numbers:
            plate_clean = plate.upper().replace(' ', '').replace('-', '')
            CarNumber.objects.create(
                user=user,
                plate_number=plate.upper(),
                plate_suffix=plate_clean[-4:] if len(plate_clean) >= 4 else plate_clean
            )
        return user


# ── Login ─────────────────────────────────────────────────
class LoginSerializer(serializers.Serializer):
    email    = serializers.EmailField()
    password = serializers.CharField(write_only=True)

    def validate(self, data):
        user = authenticate(username=data['email'].lower(), password=data['password'])
        if not user:
            raise serializers.ValidationError("Invalid email or password.")
        if not user.is_active:
            raise serializers.ValidationError("Your account has been suspended. Contact admin.")
        data['user'] = user
        return data


# ── User Profile ──────────────────────────────────────────
class UserProfileSerializer(serializers.ModelSerializer):
    mobiles   = MobileNumberSerializer(many=True, read_only=True)
    car_count = serializers.SerializerMethodField()
    cars      = serializers.SerializerMethodField()

    class Meta:
        model  = User
        fields = [
            'id', 'email', 'full_name', 'block_name', 'flat_number',
            'role', 'is_active', 'date_joined', 'mobiles', 'car_count', 'cars'
        ]
        read_only_fields = ['email', 'role', 'is_active', 'date_joined']

    def get_car_count(self, obj):
        return obj.cars.count()

    def get_cars(self, obj):
        from cars.serializers import CarNumberSerializer
        return CarNumberSerializer(obj.cars.all(), many=True).data


class UpdateProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model  = User
        fields = ['full_name', 'block_name', 'flat_number']


# ── Admin User Serializer ─────────────────────────────────
class AdminUserSerializer(serializers.ModelSerializer):
    mobiles      = MobileNumberSerializer(many=True, read_only=True)
    cars         = serializers.SerializerMethodField()
    mobile_count = serializers.SerializerMethodField()
    car_count    = serializers.SerializerMethodField()

    class Meta:
        model  = User
        fields = [
            'id', 'email', 'full_name', 'block_name', 'flat_number',
            'role', 'is_active', 'is_staff', 'date_joined',
            'mobiles', 'mobile_count', 'cars', 'car_count'
        ]

    def get_cars(self, obj):
        from cars.serializers import CarNumberSerializer
        return CarNumberSerializer(obj.cars.all(), many=True).data

    def get_mobile_count(self, obj):
        return obj.mobiles.count()

    def get_car_count(self, obj):
        return obj.cars.count()
