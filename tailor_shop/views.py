from urllib.parse import urlencode

from django.conf import settings
from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render

from .forms import AppointmentInquiryForm
from .models import Shirt, TailoringService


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
        "selected_fabric": fabric,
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
    return render(request, "tailor_shop/shirt_detail.html", {
        "shirt": shirt,
        "whatsapp_url": whatsapp_url,
    })


def contact(request):
    form = AppointmentInquiryForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Thank you. Your appointment request has been received.")
        return redirect("contact")
    return render(request, "tailor_shop/contact.html", {"form": form})


def page_not_found(request, exception):
    return render(request, "404.html", status=404)
