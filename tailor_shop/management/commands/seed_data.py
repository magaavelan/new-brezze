from django.core.management.base import BaseCommand

from tailor_shop.models import Shirt, TailoringService


SERVICES = [
    {
        "name": "Made-to-Measure Shirts",
        "slug": "made-to-measure-shirts",
        "category": TailoringService.Category.CUSTOM_STITCHING,
        "starting_price": "1499.00",
        "turnaround_days": "3-5 Days",
        "description": "A considered fit, shaped to your measurements and finished with your choice of details.",
        "is_featured": True,
        "display_order": 1,
    },
    {
        "name": "Suits & Blazers",
        "slug": "suits-blazers",
        "category": TailoringService.Category.SUITS_BLAZERS,
        "starting_price": "8999.00",
        "turnaround_days": "10-14 Days",
        "description": "Personal tailoring for work, celebrations, and every occasion in between.",
        "is_featured": True,
        "display_order": 2,
    },
    {
        "name": "Expert Alterations",
        "slug": "expert-alterations",
        "category": TailoringService.Category.ALTERATIONS,
        "starting_price": "399.00",
        "turnaround_days": "2-4 Days",
        "description": "Thoughtful adjustments that help your existing favourites fit just right.",
        "is_featured": True,
        "display_order": 3,
    },
    {
        "name": "Wedding & Occasion Wear",
        "slug": "wedding-occasion-wear",
        "category": TailoringService.Category.ETHNIC_WEDDING,
        "starting_price": "4999.00",
        "turnaround_days": "7-14 Days",
        "description": "Custom-finished occasion pieces with careful attention to fabric and detail.",
        "is_featured": True,
        "display_order": 4,
    },
]

SHIRTS = [
    {
        "title": "Coastal Linen Shirt",
        "slug": "coastal-linen-shirt",
        "fabric": "Pure Linen",
        "weave": Shirt.Weave.PURE_LINEN,
        "color": "Natural Ecru",
        "available_sizes": "38, 40, 42, 44",
        "price": "2499.00",
        "description": "Breathable linen with a relaxed drape and a clean, versatile finish.",
        "availability": Shirt.Availability.READY_TO_STITCH,
        "in_stock": True,
        "is_featured": True,
    },
    {
        "title": "Everyday Oxford",
        "slug": "everyday-oxford",
        "fabric": "Oxford Cotton",
        "weave": Shirt.Weave.OXFORD,
        "color": "Soft White",
        "available_sizes": "38, 40, 42, 44, 46",
        "price": "1999.00",
        "description": "A dependable cotton Oxford, finished for comfort from morning to evening.",
        "availability": Shirt.Availability.READY_TO_STITCH,
        "in_stock": True,
        "is_featured": True,
    },
    {
        "title": "Blue Giza Classic",
        "slug": "blue-giza-classic",
        "fabric": "Giza Cotton",
        "weave": Shirt.Weave.GIZA_COTTON,
        "color": "Sky Blue",
        "available_sizes": "40, 42, 44",
        "price": "3299.00",
        "description": "Smooth, lightweight cotton in a timeless shade of blue.",
        "availability": Shirt.Availability.MADE_TO_MEASURE,
        "in_stock": True,
        "is_featured": True,
    },
    {
        "title": "Evening Poplin",
        "slug": "evening-poplin",
        "fabric": "Cotton Poplin",
        "weave": Shirt.Weave.POPLIN,
        "color": "Deep Navy",
        "available_sizes": "38, 40, 42",
        "price": "2199.00",
        "description": "Crisp poplin with a refined finish for a more polished look.",
        "availability": Shirt.Availability.SOLD_OUT,
        "in_stock": False,
        "is_featured": True,
    },
]


class Command(BaseCommand):
    help = "Create or update representative New Breeze Tailors sample services and shirts."

    def handle(self, *args, **options):
        for service in SERVICES:
            TailoringService.objects.update_or_create(
                slug=service["slug"], defaults=service
            )
        for shirt in SHIRTS:
            Shirt.objects.update_or_create(slug=shirt["slug"], defaults=shirt)
        self.stdout.write(self.style.SUCCESS(
            f"Seeded {len(SERVICES)} sample services and {len(SHIRTS)} sample shirts."
        ))
