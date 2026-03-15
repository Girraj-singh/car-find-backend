"""
Management command: python manage.py seed_data
Creates admin user and sample residents (no Block/Flat FK models)
"""
from django.core.management.base import BaseCommand
from accounts.models import User, MobileNumber
from cars.models import CarNumber


class Command(BaseCommand):
    help = 'Seed initial data for C4D app'

    def handle(self, *args, **kwargs):
        self.stdout.write('🌱 Seeding C4D database...\n')

        # ── Admin User ───────────────────────────────────
        admin_email = 'admin@c4d.com'
        if not User.objects.filter(email=admin_email).exists():
            admin = User.objects.create_superuser(
                email=admin_email,
                password='admin@123',
                full_name='C4D Administrator',
                role='admin'
            )
            MobileNumber.objects.create(user=admin, number='+91 98000 00001', is_primary=True)
            self.stdout.write(f'  ✓ Admin: {admin_email} / admin@123')

        # ── Sample Residents ─────────────────────────────
        residents = [
            {
                'email': 'rahul.sharma@c4d.com', 'full_name': 'Rahul Sharma',
                'block_name': 'A', 'flat_number': 'A101',
                'mobile': '+91 98765 43210',
                'cars': ['MH 12 AB 1234', 'MH 12 CD 5678']
            },
            {
                'email': 'priya.patel@c4d.com', 'full_name': 'Priya Patel',
                'block_name': 'B', 'flat_number': 'B105',
                'mobile': '+91 87654 32109',
                'cars': ['MH 14 EF 9012']
            },
            {
                'email': 'amit.kumar@c4d.com', 'full_name': 'Amit Kumar',
                'block_name': 'C', 'flat_number': 'C110',
                'mobile': '+91 76543 21098',
                'cars': ['GJ 01 GH 3456', 'GJ 05 IJ 7890']
            },
            {
                'email': 'sneha.reddy@c4d.com', 'full_name': 'Sneha Reddy',
                'block_name': 'A', 'flat_number': 'A115',
                'mobile': '+91 65432 10987',
                'cars': ['KA 03 KL 1122']
            },
            {
                'email': 'vijay.singh@c4d.com', 'full_name': 'Vijay Singh',
                'block_name': 'D', 'flat_number': 'D108',
                'mobile': '+91 54321 09876',
                'cars': ['DL 9C MN 3344']
            },
        ]

        for r in residents:
            if User.objects.filter(email=r['email']).exists():
                continue
            user = User.objects.create_user(
                email=r['email'],
                password='resident@123',
                full_name=r['full_name'],
                block_name=r['block_name'],
                flat_number=r['flat_number'],
                role='user'
            )
            MobileNumber.objects.create(user=user, number=r['mobile'], is_primary=True)
            for plate in r['cars']:
                CarNumber.objects.create(user=user, plate_number=plate)
            self.stdout.write(f"  ✓ Resident: {r['full_name']} ({r['email']})")

        self.stdout.write(self.style.SUCCESS('\n✅ Seeding complete!\n'))
        self.stdout.write('  Admin Login:    admin@c4d.com  /  admin@123')
        self.stdout.write('  Resident Login: rahul.sharma@c4d.com  /  resident@123\n')
