from django.core.validators import MinValueValidator, RegexValidator
from django.db import models
from django.utils.text import slugify


class TailoringService(models.Model):
    class Category(models.TextChoices):
        CUSTOM_STITCHING = "custom-stitching", "Custom Stitching"
        ALTERATIONS = "alterations", "Alterations"
        SUITS_BLAZERS = "suits-blazers", "Suits & Blazers"
        ETHNIC_WEDDING = "ethnic-wedding", "Ethnic & Wedding"

    name = models.CharField(max_length=120)
    slug = models.SlugField(max_length=140, unique=True, blank=True)
    category = models.CharField(max_length=32, choices=Category.choices)
    starting_price = models.DecimalField(
        max_digits=8, decimal_places=2, null=True, blank=True,
        validators=[MinValueValidator(0)],
    )
    turnaround_days = models.CharField(max_length=40)
    description = models.TextField()
    image = models.ImageField(upload_to="services/", blank=True)
    is_featured = models.BooleanField(default=False)
    display_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["display_order", "name"]

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)


class Shirt(models.Model):
    title = models.CharField(max_length=120)
    slug = models.SlugField(max_length=140, unique=True, blank=True)
    fabric = models.CharField(max_length=80)
    color = models.CharField(max_length=60)
    available_sizes = models.CharField(max_length=120)
    price = models.DecimalField(
        max_digits=8, decimal_places=2, validators=[MinValueValidator(0)]
    )
    description = models.TextField()
    image = models.ImageField(upload_to="shirts/", blank=True)
    in_stock = models.BooleanField(default=True)
    is_featured = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "title"]

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        super().save(*args, **kwargs)


class AppointmentInquiry(models.Model):
    customer_name = models.CharField(max_length=120)
    phone = models.CharField(
        max_length=24,
        validators=[RegexValidator(
            regex=r"^\+?[0-9\s().-]{7,23}$",
            message="Enter a valid phone number.",
        )],
    )
    service_interest = models.CharField(max_length=120, blank=True)
    preferred_date = models.DateField(null=True, blank=True)
    message = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Appointment inquiry"
        verbose_name_plural = "Appointment inquiries"

    def __str__(self):
        return f"{self.customer_name} — {self.created_at:%Y-%m-%d}"
