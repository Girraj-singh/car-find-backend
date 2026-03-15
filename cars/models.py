"""cars/models.py"""
import qrcode, io, os
from django.db import models
from django.core.files.base import ContentFile
from django.conf import settings


class CarNumber(models.Model):
    user         = models.ForeignKey('accounts.User', on_delete=models.CASCADE, related_name='cars')
    plate_number = models.CharField(max_length=20)
    plate_suffix = models.CharField(max_length=4, db_index=True)  # last 4 digits for fast search
    qr_code_data = models.CharField(max_length=100, blank=True, unique=True)
    qr_image     = models.ImageField(upload_to='qrcodes/', blank=True, null=True)
    created_at   = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table   = 'car_numbers'
        ordering   = ['-created_at']

    def __str__(self):
        return f"{self.plate_number} ({self.user.full_name})"

    def save(self, *args, **kwargs):
        plate_clean = self.plate_number.upper().replace(' ', '').replace('-', '')
        self.plate_number = self.plate_number.upper()
        self.plate_suffix = plate_clean[-4:] if len(plate_clean) >= 4 else plate_clean

        if not self.qr_code_data:
            self.qr_code_data = f"C4D:{plate_clean}"

        super().save(*args, **kwargs)

        # Generate QR image
        if not self.qr_image:
            self._generate_qr()

    def _generate_qr(self):
        qr = qrcode.QRCode(version=1, box_size=8, border=2)
        qr.add_data(self.qr_code_data)
        qr.make(fit=True)
        img = qr.make_image(fill_color='black', back_color='white')
        buf = io.BytesIO()
        img.save(buf, format='PNG')
        filename = f"qr_{self.plate_number.replace(' ','_')}.png"
        self.qr_image.save(filename, ContentFile(buf.getvalue()), save=True)


class SearchLog(models.Model):
    SEARCH_TYPES = [('digit', 'Digit Search'), ('qr', 'QR Search')]

    searched_by  = models.ForeignKey('accounts.User', on_delete=models.SET_NULL, null=True)
    query_text   = models.CharField(max_length=50)
    search_type  = models.CharField(max_length=10, choices=SEARCH_TYPES, default='digit')
    result_found = models.BooleanField(default=False)
    searched_at  = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'search_logs'
        ordering = ['-searched_at']

    def __str__(self):
        return f"{self.query_text} by {self.searched_by}"
