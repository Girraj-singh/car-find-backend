"""
accounts/models.py
Custom User model - block_name and flat_number as plain text fields
"""
import random, string
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.db import models
from django.utils import timezone
from datetime import timedelta


class UserManager(BaseUserManager):
    def create_user(self, email, password=None, **extra):
        if not email:
            raise ValueError('Email is required')
        email = self.normalize_email(email)
        user = self.model(email=email, **extra)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra):
        extra.setdefault('is_staff', True)
        extra.setdefault('is_superuser', True)
        extra.setdefault('role', 'admin')
        return self.create_user(email, password, **extra)


class User(AbstractBaseUser, PermissionsMixin):
    ROLE_CHOICES = [('user', 'Resident'), ('admin', 'Admin')]

    email       = models.EmailField(unique=True)
    full_name   = models.CharField(max_length=150)
    block_name  = models.CharField(max_length=50, blank=True, default='')
    flat_number = models.CharField(max_length=30, blank=True, default='')
    role        = models.CharField(max_length=10, choices=ROLE_CHOICES, default='user')
    is_active   = models.BooleanField(default=True)
    is_staff    = models.BooleanField(default=False)
    date_joined = models.DateTimeField(default=timezone.now)

    objects = UserManager()

    USERNAME_FIELD  = 'email'
    REQUIRED_FIELDS = ['full_name']

    class Meta:
        db_table = 'users'

    def __str__(self):
        return f"{self.full_name} ({self.email})"

    @property
    def is_admin(self):
        return self.role == 'admin'


class MobileNumber(models.Model):
    user       = models.ForeignKey(User, on_delete=models.CASCADE, related_name='mobiles')
    number     = models.CharField(max_length=15)
    is_primary = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'mobile_numbers'
        unique_together = ('user', 'number')

    def __str__(self):
        return f"{self.user.full_name} - {self.number}"

    def save(self, *args, **kwargs):
        if not self.pk and not MobileNumber.objects.filter(user=self.user).exists():
            self.is_primary = True
        super().save(*args, **kwargs)


class OTPToken(models.Model):
    email      = models.EmailField()
    otp_code   = models.CharField(max_length=6)
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField()
    is_used    = models.BooleanField(default=False)

    class Meta:
        db_table = 'otp_tokens'

    def __str__(self):
        return f"OTP for {self.email}"

    def save(self, *args, **kwargs):
        if not self.expires_at:
            self.expires_at = timezone.now() + timedelta(minutes=10)
        super().save(*args, **kwargs)

    @property
    def is_valid(self):
        return not self.is_used and timezone.now() < self.expires_at

    @staticmethod
    def generate_otp():
        return ''.join(random.choices(string.digits, k=6))

    @classmethod
    def create_for_email(cls, email):
        cls.objects.filter(email=email, is_used=False).update(is_used=True)
        return cls.objects.create(
            email=email,
            otp_code=cls.generate_otp(),
            expires_at=timezone.now() + timedelta(minutes=10)
        )
