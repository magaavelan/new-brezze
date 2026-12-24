import csv

from django.contrib import admin
from django.http import HttpResponse

from .models import AppointmentInquiry, FittingInquiry, Shirt, TailoringService


@admin.register(TailoringService)
class TailoringServiceAdmin(admin.ModelAdmin):
    list_display = ("name", "category", "starting_price", "turnaround_days", "is_featured", "display_order")
    list_filter = ("category", "is_featured")
    search_fields = ("name", "description")
    list_editable = ("starting_price", "is_featured", "display_order")
    prepopulated_fields = {"slug": ("name",)}


@admin.register(Shirt)
class ShirtAdmin(admin.ModelAdmin):
    list_display = ("title", "weave", "color", "price", "availability", "in_stock", "is_featured", "created_at")
    list_filter = ("weave", "availability", "fabric", "in_stock", "is_featured", "color")
    search_fields = ("title", "fabric", "weave", "color", "description")
    list_editable = ("price", "availability", "in_stock", "is_featured")
    prepopulated_fields = {"slug": ("title",)}


@admin.register(AppointmentInquiry)
class AppointmentInquiryAdmin(admin.ModelAdmin):
    list_display = ("customer_name", "phone", "service_interest", "preferred_date", "created_at")
    list_filter = ("preferred_date", "created_at", "service_interest")
    search_fields = ("customer_name", "phone", "message")
    readonly_fields = ("created_at",)


@admin.action(description="Export selected fitting inquiries to CSV")
def export_fitting_inquiries_csv(modeladmin, request, queryset):
    response = HttpResponse(content_type="text/csv")
    response["Content-Disposition"] = 'attachment; filename="fitting-inquiries.csv"'
    writer = csv.writer(response)
    writer.writerow([
        "Name",
        "Phone",
        "Inquiry type",
        "Fit preference",
        "Fabric or occasion",
        "Preferred slot",
        "Shirt reference",
        "Notes",
        "Status",
        "Created at",
    ])
    for inquiry in queryset.select_related("shirt_reference"):
        writer.writerow([
            inquiry.name,
            inquiry.phone,
            inquiry.get_inquiry_type_display(),
            inquiry.get_fit_preference_display(),
            inquiry.fabric_or_occasion,
            inquiry.get_preferred_slot_display(),
            inquiry.shirt_reference.title if inquiry.shirt_reference else "",
            inquiry.notes,
            inquiry.get_status_display(),
            inquiry.created_at.isoformat(),
        ])
    return response


@admin.register(FittingInquiry)
class FittingInquiryAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "phone",
        "inquiry_type",
        "fit_preference",
        "preferred_slot",
        "shirt_reference",
        "status",
        "created_at",
    )
    list_filter = ("status", "inquiry_type", "preferred_slot")
    search_fields = (
        "name",
        "phone",
        "fabric_or_occasion",
        "notes",
        "shirt_reference__title",
    )
    readonly_fields = ("created_at",)
    date_hierarchy = "created_at"
    actions = (export_fitting_inquiries_csv,)
