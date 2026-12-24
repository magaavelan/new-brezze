from urllib.parse import urlencode

from django.conf import settings
from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse

from .forms import AppointmentInquiryForm, FittingInquiryForm
from .models import FittingInquiry, Shirt, TailoringService


def home(request):
    return render(request, "tailor_shop/home.html", {
        "services": TailoringService.objects.filter(is_featured=True)[:4],
        "shirts": Shirt.objects.filter(is_featured=True, in_stock=True)[:4],
    })


def services(request):
    selected_category = request.GET.get("category", "")
    valid_categories = {value for value, _ in TailoringService.Category.choices}
    service_list = TailoringService.objects.all()
    if selected_category in valid_categories:
        service_list = service_list.filter(category=selected_category)
    else:
        selected_category = ""
    return render(request, "tailor_shop/services.html", {
        "services": service_list,
        "categories": TailoringService.Category.choices,
        "selected_category": selected_category,
    })


def shirts(request):
    product_list = Shirt.objects.all()
    fabrics = list(
        Shirt.objects.order_by("fabric").values_list("fabric", flat=True).distinct()
    )
    fabric = request.GET.get("fabric", "")
    if fabric in fabrics:
        product_list = product_list.filter(fabric=fabric)
    else:
        fabric = ""

    weaves = list(Shirt.Weave.choices)
    valid_weaves = {value for value, _ in weaves}
    weave = request.GET.get("weave", "")
    if weave in valid_weaves:
        product_list = product_list.filter(weave=weave)
    else:
        weave = ""

    colors = list(
        Shirt.objects.order_by("color").values_list("color", flat=True).distinct()
    )
    color = request.GET.get("color", "")
    if color in colors:
        product_list = product_list.filter(color=color)
    else:
        color = ""

    availabilities = list(Shirt.Availability.choices)
    valid_availabilities = {value for value, _ in availabilities}
    availability = request.GET.get("availability", "")
    if availability in valid_availabilities:
        product_list = product_list.filter(availability=availability)
    else:
        availability = ""

    stock = request.GET.get("stock", "")
    if stock == "in":
        product_list = product_list.filter(in_stock=True)
    elif stock == "out":
        product_list = product_list.filter(in_stock=False)
    else:
        stock = ""

    sort = request.GET.get("sort", "newest")
    sort_fields = {
        "price_asc": "price",
        "price_desc": "-price",
        "newest": "-created_at",
    }
    if sort not in sort_fields:
        sort = "newest"

    return render(request, "tailor_shop/shirts.html", {
        "shirts": product_list.order_by(sort_fields[sort], "title"),
        "fabrics": fabrics,
        "weaves": weaves,
        "colors": colors,
        "availabilities": availabilities,
        "selected_fabric": fabric,
        "selected_weave": weave,
        "selected_color": color,
        "selected_availability": availability,
        "selected_stock": stock,
        "selected_sort": sort,
    })


def shirt_detail(request, slug):
    shirt = get_object_or_404(Shirt, slug=slug)
    whatsapp_url = ""
    if settings.SHOP_WHATSAPP_NUMBER:
        message = (
            f"Hello, I am interested in {shirt.title} "
            f"({shirt.fabric}, {shirt.color}) priced at "
            f"{settings.SHOP_CURRENCY_SYMBOL}{shirt.price:,.2f}."
        )
        whatsapp_url = (
            f"https://wa.me/{settings.SHOP_WHATSAPP_NUMBER}?"
            f"{urlencode({'text': message})}"
        )
    contact_url = reverse("contact")
    return render(request, "tailor_shop/shirt_detail.html", {
        "shirt": shirt,
        "whatsapp_url": whatsapp_url,
        "shirt_inquiry_url": f"{contact_url}?{urlencode({'inquiry_type': FittingInquiry.InquiryType.SHIRT_INQUIRY, 'shirt': shirt.slug})}",
        "swatch_url": f"{contact_url}?{urlencode({'inquiry_type': FittingInquiry.InquiryType.SWATCH_REQUEST, 'shirt': shirt.slug})}",
    })


def _contact_initial(request):
    initial = {}
    valid_inquiry_types = {value for value, _ in FittingInquiry.InquiryType.choices}
    valid_fit_preferences = {value for value, _ in FittingInquiry.FitPreference.choices}
    valid_slots = {value for value, _ in FittingInquiry.PreferredSlot.choices}

    inquiry_type = request.GET.get("inquiry_type", "")
    if inquiry_type in valid_inquiry_types:
        initial["inquiry_type"] = inquiry_type

    fit_preference = request.GET.get("fit_preference", "")
    if fit_preference in valid_fit_preferences:
        initial["fit_preference"] = fit_preference

    preferred_slot = request.GET.get("preferred_slot", "")
    if preferred_slot in valid_slots:
        initial["preferred_slot"] = preferred_slot

    fabric_or_occasion = request.GET.get("fabric_or_occasion", "").strip()
    if fabric_or_occasion:
        initial["fabric_or_occasion"] = fabric_or_occasion

    shirt = Shirt.objects.filter(slug=request.GET.get("shirt", "")).first()
    if shirt:
        initial["shirt_reference"] = shirt
        if "fabric_or_occasion" not in initial:
            initial["fabric_or_occasion"] = f"{shirt.fabric} - {shirt.color}"

    return initial


def _inquiry_whatsapp_url(inquiry):
    if not settings.SHOP_WHATSAPP_NUMBER:
        return ""

    shirt_text = "No specific shirt"
    if inquiry.shirt_reference:
        shirt_text = (
            f"{inquiry.shirt_reference.title}"
            f" ({inquiry.shirt_reference.fabric}, {inquiry.shirt_reference.color})"
        )
    message = "\n".join([
        "Hello New Breeze Tailors, I would like to enquire about tailoring.",
        f"Name: {inquiry.name}",
        f"Phone: {inquiry.phone}",
        f"Inquiry type: {inquiry.get_inquiry_type_display()}",
        f"Fit preference: {inquiry.get_fit_preference_display()}",
        f"Fabric or occasion: {inquiry.fabric_or_occasion or 'Not specified'}",
        f"Time window in Polur: {inquiry.get_preferred_slot_display()}",
        f"Shirt reference: {shirt_text}",
        f"Notes: {inquiry.notes or 'None'}",
    ])
    return (
        f"https://wa.me/{settings.SHOP_WHATSAPP_NUMBER}?"
        f"{urlencode({'text': message})}"
    )


def contact(request):
    # Keep accepting the original prototype payload for existing integrations.
    if request.method == "POST" and "customer_name" in request.POST and "name" not in request.POST:
        legacy_form = AppointmentInquiryForm(request.POST)
        if legacy_form.is_valid():
            legacy_form.save()
            FittingInquiry.objects.create(
                name=legacy_form.cleaned_data["customer_name"],
                phone=legacy_form.cleaned_data["phone"],
                inquiry_type=FittingInquiry.InquiryType.FITTING,
                fit_preference=FittingInquiry.FitPreference.CLASSIC,
                fabric_or_occasion=legacy_form.cleaned_data["service_interest"] or "Appointment fitting",
                preferred_slot=FittingInquiry.PreferredSlot.MORNING,
                notes=legacy_form.cleaned_data["message"],
            )
            messages.success(request, "Thank you. Your appointment request has been received.")
            return redirect("contact")
        return render(request, "tailor_shop/contact.html", {"form": legacy_form})

    form = FittingInquiryForm(request.POST or None, initial=_contact_initial(request))
    if request.method == "POST" and form.is_valid():
        inquiry = form.save()
        whatsapp_url = _inquiry_whatsapp_url(inquiry)
        messages.success(
            request,
            "Your inquiry has been saved. Continue on WhatsApp to confirm the details.",
        )
        return render(request, "tailor_shop/contact.html", {
            "form": FittingInquiryForm(),
            "whatsapp_url": whatsapp_url,
            "submitted_inquiry": inquiry,
        })
    return render(request, "tailor_shop/contact.html", {
        "form": form,
        "whatsapp_url": "",
    })


def page_not_found(request, exception):
    return render(request, "404.html", status=404)
