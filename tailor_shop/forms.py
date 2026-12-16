from datetime import date

from django import forms
from django.core.exceptions import ValidationError

from .models import AppointmentInquiry, TailoringService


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
