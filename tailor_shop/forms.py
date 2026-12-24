from datetime import date

from django import forms
from django.core.exceptions import ValidationError

from .models import AppointmentInquiry, FittingInquiry, Shirt, TailoringService


class FittingInquiryForm(forms.ModelForm):
    website = forms.CharField(
        required=False,
        label="",
        widget=forms.TextInput(attrs={
            "autocomplete": "off",
            "tabindex": "-1",
            "aria-hidden": "true",
            "class": "honeypot-field",
        }),
    )

    class Meta:
        model = FittingInquiry
        fields = (
            "name",
            "phone",
            "inquiry_type",
            "fit_preference",
            "fabric_or_occasion",
            "preferred_slot",
            "shirt_reference",
            "notes",
        )
        widgets = {
            "name": forms.TextInput(attrs={"autocomplete": "name"}),
            "phone": forms.TextInput(attrs={"type": "tel", "autocomplete": "tel"}),
            "fabric_or_occasion": forms.TextInput(attrs={
                "placeholder": "For example: Pure Linen for a summer wedding",
            }),
            "notes": forms.Textarea(attrs={"rows": 4}),
        }
        labels = {
            "name": "Your name",
            "inquiry_type": "What can we help with?",
            "fit_preference": "Fit preference",
            "fabric_or_occasion": "Fabric or occasion",
            "preferred_slot": "Preferred time window in Polur",
            "shirt_reference": "Shirt reference",
            "notes": "Notes or special details",
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["shirt_reference"].queryset = Shirt.objects.order_by("title")
        self.fields["shirt_reference"].empty_label = "No specific shirt"
        self.fields["fabric_or_occasion"].required = True
        self.fields["preferred_slot"].help_text = "Morning or Evening appointments are available in Polur."

    def clean_website(self):
        website = self.cleaned_data.get("website", "")
        if website:
            raise ValidationError("This submission could not be accepted.")
        return website


class AppointmentInquiryForm(forms.ModelForm):
    service_interest = forms.ChoiceField(required=False)

    class Meta:
        model = AppointmentInquiry
        fields = ("customer_name", "phone", "service_interest", "preferred_date", "message")
        widgets = {
            "customer_name": forms.TextInput(attrs={"autocomplete": "name"}),
            "phone": forms.TextInput(attrs={"type": "tel", "autocomplete": "tel"}),
            "preferred_date": forms.DateInput(attrs={"type": "date"}),
            "message": forms.Textarea(attrs={"rows": 4}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        services = TailoringService.objects.order_by("display_order", "name")
        self.fields["service_interest"].choices = [
            ("", "Choose a service"),
            *((service.name, service.name) for service in services),
        ]
        self.fields["preferred_date"].widget.attrs["min"] = date.today().isoformat()

    def clean_preferred_date(self):
        preferred_date = self.cleaned_data.get("preferred_date")
        if preferred_date and preferred_date < date.today():
            raise ValidationError("Choose today or a future date.")
        return preferred_date
