from django.contrib import admin
from .models import AppointmentInquiry, Shirt, TailoringService


@admin.register(TailoringService)
class TailoringServiceAdmin(admin.ModelAdmin):
    list_display = ("name", "category", "starting_price", "turnaround_days", "is_featured", "display_order")
    list_filter = ("category", "is_featured")
    search_fields = ("name", "description")
    list_editable = ("starting_price", "is_featured", "display_order")
    prepopulated_fields = {"slug": ("name",)}


@admin.register(Shirt)
class ShirtAdmin(admin.ModelAdmin):
    list_display = ("title", "fabric", "color", "price", "in_stock", "is_featured", "created_at")
    list_filter = ("fabric", "in_stock", "is_featured", "color")
    search_fields = ("title", "fabric", "color", "description")
    list_editable = ("price", "in_stock", "is_featured")
    prepopulated_fields = {"slug": ("title",)}


@admin.register(AppointmentInquiry)
class AppointmentInquiryAdmin(admin.ModelAdmin):
    list_display = ("customer_name", "phone", "service_interest", "preferred_date", "created_at")
    list_filter = ("preferred_date", "created_at", "service_interest")
    search_fields = ("customer_name", "phone", "message")
    readonly_fields = ("created_at",)
