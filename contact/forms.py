from django import forms
from .models import ContactMessage
from main.mixins import HoneypotFormMixin, StyledFormMixin


class ContactForm(HoneypotFormMixin, StyledFormMixin, forms.ModelForm):
    class Meta:
        model = ContactMessage
        fields = ["name", "email", "subject", "message"]
