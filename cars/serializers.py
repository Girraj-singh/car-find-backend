"""cars/serializers.py"""
from rest_framework import serializers
from .models import CarNumber, SearchLog


class CarNumberSerializer(serializers.ModelSerializer):
    qr_image_url = serializers.SerializerMethodField()

    class Meta:
        model  = CarNumber
        fields = ['id', 'plate_number', 'plate_suffix', 'qr_code_data', 'qr_image_url', 'created_at']
        read_only_fields = ['plate_suffix', 'qr_code_data', 'qr_image_url', 'created_at']

    def get_qr_image_url(self, obj):
        if obj.qr_image:
            request = self.context.get('request')
            if request:
                return request.build_absolute_uri(obj.qr_image.url)
        return None


class CarSearchResultSerializer(serializers.ModelSerializer):
    """Returned when a search finds a car owner"""
    owner_name    = serializers.CharField(source='user.full_name')
    owner_block   = serializers.CharField(source='user.block_name', default='')
    owner_flat    = serializers.CharField(source='user.flat_number', default='')
    owner_mobiles = serializers.SerializerMethodField()

    class Meta:
        model  = CarNumber
        fields = ['plate_number', 'owner_name', 'owner_block', 'owner_flat', 'owner_mobiles']

    def get_owner_mobiles(self, obj):
        return list(obj.user.mobiles.values_list('number', flat=True))


class SearchLogSerializer(serializers.ModelSerializer):
    searched_by_name = serializers.CharField(source='searched_by.full_name', default='Unknown')

    class Meta:
        model  = SearchLog
        fields = ['id', 'searched_by_name', 'query_text', 'search_type', 'result_found', 'searched_at']
