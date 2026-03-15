# cars/migrations/0001_initial.py
from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    initial = True

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name='CarNumber',
            fields=[
                ('id',           models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('plate_number', models.CharField(max_length=20)),
                ('plate_suffix', models.CharField(db_index=True, max_length=4)),
                ('qr_code_data', models.CharField(blank=True, max_length=100, unique=True)),
                ('qr_image',     models.ImageField(blank=True, null=True, upload_to='qrcodes/')),
                ('created_at',   models.DateTimeField(auto_now_add=True)),
                ('user',         models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='cars', to=settings.AUTH_USER_MODEL)),
            ],
            options={'db_table': 'car_numbers', 'ordering': ['-created_at']},
        ),
        migrations.CreateModel(
            name='SearchLog',
            fields=[
                ('id',           models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('query_text',   models.CharField(max_length=50)),
                ('search_type',  models.CharField(max_length=10)),
                ('result_found', models.BooleanField(default=False)),
                ('searched_at',  models.DateTimeField(auto_now_add=True)),
                ('searched_by',  models.ForeignKey(null=True, on_delete=django.db.models.deletion.SET_NULL, to=settings.AUTH_USER_MODEL)),
            ],
            options={'db_table': 'search_logs'},
        ),
    ]
