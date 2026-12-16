from datetime import date, timedelta
from urllib.parse import parse_qs, urlsplit

from django.core.management import call_command
from django.test import TestCase, override_settings
from django.urls import reverse

from .models import AppointmentInquiry, Shirt, TailoringService


class TailorShopTests(TestCase):
    def setUp(self):
        self.service = TailoringService.objects.create(
            name="Made-to-Measure Shirt",
            category=TailoringService.Category.CUSTOM_STITCHING,
            starting_price="1500.00",
            turnaround_days="3-5 Days",
            description="A shirt made to your measurements.",
            is_featured=True,
        )
        self.shirt = Shirt.objects.create(
            title="Coastal Linen",
            fabric="Pure Linen",
            color="Natural",
            available_sizes="38, 40, 42",
            price="2400.00",
            description="A breathable linen shirt.",
            in_stock=True,
            is_featured=True,
        )
        self.oxford = Shirt.objects.create(
            title="Oxford Classic",
            fabric="Oxford Cotton",
            color="White",
            available_sizes="40, 42",
            price="1800.00",
            description="A classic Oxford shirt.",
            in_stock=False,
        )

    def test_slugs_are_generated_when_omitted(self):
        self.assertEqual(self.service.slug, "made-to-measure-shirt")
        self.assertEqual(self.shirt.slug, "coastal-linen")

    def test_homepage_renders_featured_content(self):
        response = self.client.get(reverse("home"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.service.name)
        self.assertContains(response, self.shirt.title)

    def test_services_can_be_filtered_by_category(self):
        response = self.client.get(
            reverse("services"),
            {"category": TailoringService.Category.CUSTOM_STITCHING},
        )
        self.assertContains(response, self.service.name)
        self.assertNotContains(response, self.oxford.title)

    def test_shirt_catalog_filters_and_sorts(self):
        response = self.client.get(
            reverse("shirts"),
            {"fabric": "Pure Linen", "stock": "in", "sort": "price_desc"},
        )
        self.assertContains(response, self.shirt.title)
        self.assertNotContains(response, self.oxford.title)

        response = self.client.get(
            reverse("shirts"), {"sort": "price_asc"}
        )
        self.assertLess(
            response.content.index(self.oxford.title.encode()),
            response.content.index(self.shirt.title.encode()),
        )

    @override_settings(SHOP_WHATSAPP_NUMBER="919876543210")
    def test_shirt_detail_builds_encoded_whatsapp_inquiry(self):
        response = self.client.get(
            reverse("shirt_detail", kwargs={"slug": self.shirt.slug})
        )
        self.assertEqual(response.status_code, 200)
        link = response.context["whatsapp_url"]
        query = parse_qs(urlsplit(link).query)
        self.assertEqual(urlsplit(link).netloc, "wa.me")
        self.assertEqual(query["text"], [
            "Hello, I am interested in Coastal Linen "
            "(Pure Linen, Natural) priced at ₹2,400.00."
        ])

    @override_settings(SHOP_WHATSAPP_NUMBER="")
    def test_shirt_detail_without_whatsapp_number_links_to_contact(self):
        response = self.client.get(
            reverse("shirt_detail", kwargs={"slug": self.shirt.slug})
        )
        self.assertEqual(response.context["whatsapp_url"], "")
        self.assertContains(response, reverse("contact"))

    def test_contact_form_saves_valid_request(self):
        response = self.client.post(reverse("contact"), {
            "customer_name": "Avery Customer",
            "phone": "+91 98765 43210",
            "service_interest": self.service.name,
            "preferred_date": (date.today() + timedelta(days=2)).isoformat(),
            "message": "Please call in the afternoon.",
        })
        self.assertRedirects(response, reverse("contact"))
        self.assertEqual(AppointmentInquiry.objects.count(), 1)
        inquiry = AppointmentInquiry.objects.get()
        self.assertEqual(inquiry.customer_name, "Avery Customer")
        self.assertEqual(inquiry.service_interest, self.service.name)

    def test_contact_form_rejects_invalid_phone_and_past_date(self):
        response = self.client.post(reverse("contact"), {
            "customer_name": "Avery Customer",
            "phone": "not a phone",
            "service_interest": "",
            "preferred_date": (date.today() - timedelta(days=1)).isoformat(),
            "message": "",
        })
        self.assertEqual(response.status_code, 200)
        self.assertEqual(AppointmentInquiry.objects.count(), 0)
        self.assertContains(response, "Enter a valid phone number.")
        self.assertContains(response, "Choose today or a future date.")

    def test_real_shop_contact_details_are_available_on_contact_page(self):
        response = self.client.get(reverse("contact"))
        self.assertContains(response, "+91 90952 30553")
        self.assertContains(response, "tel:+919095230553")
        self.assertContains(response, "https://wa.me/919095230553?text=")
        self.assertContains(
            response,
            "176, Bazaar Street, Old Bus Stand, Polur, Tamil Nadu 606803",
        )
        self.assertContains(
            response,
            "Mon – Sat: 9:00 AM – 9:00 PM | Sun: 9:00 AM – 1:00 PM",
        )
        self.assertContains(
            response, "https://maps.app.goo.gl/YsuXsEL4rwQ38skq5"
        )
        self.assertContains(response, "https://www.google.com/maps?q=")

    def test_brand_logo_is_used_for_navbar_and_favicon(self):
        response = self.client.get(reverse("home"))
        self.assertContains(response, "images/NBlogo.png")
        self.assertContains(response, "images/NBlogo2.webp")
        self.assertContains(response, 'rel="icon" type="image/webp"')

    def test_shared_phone_and_whatsapp_links_render_on_other_pages(self):
        response = self.client.get(reverse("shirts"))
        self.assertContains(response, "tel:+919095230553")
        self.assertContains(response, "https://wa.me/919095230553?text=")

    def test_seed_command_is_repeatable(self):
        call_command("seed_data", verbosity=0)
        first_counts = (TailoringService.objects.count(), Shirt.objects.count())
        call_command("seed_data", verbosity=0)
        self.assertEqual(
            (TailoringService.objects.count(), Shirt.objects.count()),
            first_counts,
        )
        self.assertGreaterEqual(first_counts[0], 4)
        self.assertGreaterEqual(first_counts[1], 4)

    @override_settings(DEBUG=False)
    def test_custom_404_page_is_rendered(self):
        response = self.client.get("/not-a-real-page/")
        self.assertEqual(response.status_code, 404)
        self.assertContains(response, "This page took a different turn.", status_code=404)
