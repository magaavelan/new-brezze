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
    class Availability(models.TextChoices):
        READY_TO_STITCH = "ready_to_stitch", "Ready to Stitch"
        MADE_TO_MEASURE = "made_to_measure", "Made-to-Measure (7\u201310 days)"
        SOLD_OUT = "sold_out", "Sold Out"

    class Weave(models.TextChoices):
        PURE_LINEN = "pure_linen", "Pure Linen"
        GIZA_COTTON = "giza_cotton", "Giza Cotton"
        OXFORD = "oxford", "Oxford"
        POPLIN = "poplin", "Poplin"
        OTHER = "other", "Other"

    title = models.CharField(max_length=120)
    slug = models.SlugField(max_length=140, unique=True, blank=True)
    fabric = models.CharField(max_length=80)
    weave = models.CharField(
        max_length=30,
        choices=Weave.choices,
        default=Weave.OTHER,
    )
    color = models.CharField(max_length=60)
    available_sizes = models.CharField(max_length=120)
    price = models.DecimalField(
        max_digits=8, decimal_places=2, validators=[MinValueValidator(0)]
    )
    description = models.TextField()
    image = models.ImageField(upload_to="shirts/", blank=True)
    availability = models.CharField(
        max_length=30,
        choices=Availability.choices,
        default=Availability.READY_TO_STITCH,
    )
    # Kept for compatibility with existing integrations and URLs. New code
    # should use availability for the customer-facing state.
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
        if self.availability == self.Availability.SOLD_OUT or not self.in_stock:
            self.availability = self.Availability.SOLD_OUT
            self.in_stock = False
        else:
            self.in_stock = True
        super().save(*args, **kwargs)

    @property
    def availability_display(self):
        """Return a consistent label for older rows that only have in_stock."""
        if not self.in_stock:
            return self.Availability.SOLD_OUT.label
        return self.get_availability_display()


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


class FittingInquiry(models.Model):
    class InquiryType(models.TextChoices):
        FITTING = "fitting", "Fitting"
        ALTERATION = "alteration", "Alteration"
        SHIRT_INQUIRY = "shirt_inquiry", "Shirt Inquiry"
        SWATCH_REQUEST = "swatch_request", "Swatch Request"

    class FitPreference(models.TextChoices):
        CLASSIC = "classic", "Classic"
        TAILORED = "tailored", "Tailored"
        SLIM = "slim", "Slim"

    class PreferredSlot(models.TextChoices):
        MORNING = "morning", "Morning"
        EVENING = "evening", "Evening"

    class Status(models.TextChoices):
        NEW = "new", "New"
        CONTACTED = "contacted", "Contacted"
        COMPLETED = "completed", "Completed"

    name = models.CharField(max_length=120)
    phone = models.CharField(
        max_length=24,
        validators=[RegexValidator(
            regex=r"^\+?[0-9\s().-]{7,23}$",
            message="Enter a valid phone number.",
        )],
    )
    inquiry_type = models.CharField(
        max_length=24,
        choices=InquiryType.choices,
        default=InquiryType.FITTING,
    )
    fit_preference = models.CharField(
        max_length=20,
        choices=FitPreference.choices,
        default=FitPreference.CLASSIC,
    )
    fabric_or_occasion = models.CharField(max_length=160, blank=True)
    preferred_slot = models.CharField(
        max_length=20,
        choices=PreferredSlot.choices,
        default=PreferredSlot.MORNING,
    )
    shirt_reference = models.ForeignKey(
        Shirt,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="fitting_inquiries",
    )
    notes = models.TextField(blank=True)
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.NEW,
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Fitting inquiry"
        verbose_name_plural = "Fitting inquiries"

    def __str__(self):
        return f"{self.name} — {self.get_inquiry_type_display()} — {self.created_at:%Y-%m-%d}"
