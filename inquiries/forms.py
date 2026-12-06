from django import forms

from .models import Inquiry


class InquiryForm(forms.ModelForm):
    # Honeypot anti-spam: field tersembunyi yang harus tetap kosong
    website = forms.CharField(required=False, widget=forms.HiddenInput)

    class Meta:
        model = Inquiry
        fields = ["name", "phone", "email", "service_type",
                  "related_service", "related_tour", "related_destination",
                  "message"]
        widgets = {
            "related_service": forms.HiddenInput,
            "related_tour": forms.HiddenInput,
            "related_destination": forms.HiddenInput,
            "message": forms.Textarea(attrs={"rows": 4}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        css = ("w-full rounded-lg border px-4 py-2.5 focus:outline-none "
               "focus:ring-2 focus:ring-blue-500")
        for name, field in self.fields.items():
            if name == "website":
                continue
            field.widget.attrs.setdefault("class", css)
        self.fields["email"].required = False
        self.fields["message"].required = False

    def clean_website(self):
        if self.cleaned_data.get("website"):
            raise forms.ValidationError("Spam terdeteksi.")
        return ""
