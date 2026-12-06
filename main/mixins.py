from django import forms
from django.utils.translation import gettext_lazy as _


class StyledFormMixin:
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field_name, field in self.fields.items():
            if isinstance(field.widget, forms.CheckboxInput):
                field.widget.attrs.update(
                    {
                        "class": "rounded-xs text-primary focus:ring-primary h-4 w-4 border-hairline bg-canvas"
                    }
                )
            else:
                field.widget.attrs.update(
                    {
                        "class": "rounded-sm border border-hairline bg-canvas text-ink px-4 py-3 w-full text-sm font-light focus:outline-none focus:ring-1 focus:ring-primary"
                    }
                )


class HoneypotFormMixin:
    """Adds a hidden field that people leave empty and bots fill in."""

    # A name browsers and password managers don't autofill.
    honeypot_field = "hp_website"

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields[self.honeypot_field] = forms.CharField(
            required=False,
            label="",
            widget=forms.TextInput(attrs={"autocomplete": "off", "tabindex": "-1"}),
        )

    def clean(self):
        cleaned_data = super().clean()
        if cleaned_data.get(self.honeypot_field):
            # A form-level error, since the field itself is hidden.
            raise forms.ValidationError(_("Your submission could not be processed."))
        return cleaned_data
