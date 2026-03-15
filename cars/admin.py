from django.contrib import admin
from .models import CarNumber, SearchLog

@admin.register(CarNumber)
class CarAdmin(admin.ModelAdmin):
    list_display  = ['plate_number', 'plate_suffix', 'user', 'created_at']
    list_filter   = ['created_at']
    search_fields = ['plate_number', 'user__full_name', 'user__email']

@admin.register(SearchLog)
class SearchLogAdmin(admin.ModelAdmin):
    list_display  = ['query_text', 'search_type', 'result_found', 'searched_by', 'searched_at']
    list_filter   = ['search_type', 'result_found']
    readonly_fields = ['searched_at']
