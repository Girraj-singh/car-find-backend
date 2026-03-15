# accounts/migrations/0001_initial.py
# Generated for User model with text-based block_name and flat_number

from django.conf import settings
from django.db import migrations, models
import django.utils.timezone


class Migration(migrations.Migration):

    initial = True

    dependencies = [
        ('auth', '0012_alter_user_first_name_max_length'),
    ]

    operations = [
        migrations.CreateModel(
            name='User',
            fields=[
                ('id',           models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('password',     models.CharField(max_length=128, verbose_name='password')),
                ('last_login',   models.DateTimeField(blank=True, null=True, verbose_name='last login')),
                ('is_superuser', models.BooleanField(default=False)),
                ('email',        models.EmailField(max_length=254, unique=True)),
                ('full_name',    models.CharField(max_length=150)),
                ('block_name',   models.CharField(blank=True, default='', max_length=50)),
                ('flat_number',  models.CharField(blank=True, default='', max_length=30)),
                ('role',         models.CharField(choices=[('user', 'Resident'), ('admin', 'Admin')], default='user', max_length=10)),
                ('is_active',    models.BooleanField(default=True)),
                ('is_staff',     models.BooleanField(default=False)),
                ('date_joined',  models.DateTimeField(default=django.utils.timezone.now)),
                ('groups',       models.ManyToManyField(blank=True, related_name='custom_user_set', to='auth.group')),
                ('user_permissions', models.ManyToManyField(blank=True, related_name='custom_user_permissions_set', to='auth.permission')),
            ],
            options={'db_table': 'users'},
        ),
        migrations.CreateModel(
            name='MobileNumber',
            fields=[
                ('id',         models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('number',     models.CharField(max_length=15)),
                ('is_primary', models.BooleanField(default=False)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('user',       models.ForeignKey(on_delete=models.CASCADE, related_name='mobiles', to=settings.AUTH_USER_MODEL)),
            ],
            options={'db_table': 'mobile_numbers', 'unique_together': {('user', 'number')}},
        ),
        migrations.CreateModel(
            name='OTPToken',
            fields=[
                ('id',         models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('email',      models.EmailField(max_length=254)),
                ('otp_code',   models.CharField(max_length=6)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('expires_at', models.DateTimeField()),
                ('is_used',    models.BooleanField(default=False)),
            ],
            options={'db_table': 'otp_tokens'},
        ),
    ]
