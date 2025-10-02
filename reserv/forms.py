from django import forms
from django.utils import timezone

from .models import Booking, Feedback


class BookingForm(forms.ModelForm):
    data_to_visit = forms.DateTimeField(
        widget=forms.DateTimeInput(
            attrs={"type": "datetime-local", "class": "form-control"}
        ),
        label="Дата и время посещения",
    )

    class Meta:
        model = Booking
        fields = [
            "email",
            "full_name",
            "phone_number",
            "count_person",
            "data_to_visit",
            "comment",
        ]
        widgets = {
            "email": forms.EmailInput(attrs={"class": "form-control"}),
            "full_name": forms.TextInput(attrs={"class": "form-control"}),
            "phone_number": forms.TextInput(attrs={"class": "form-control"}),
            "count_person": forms.NumberInput(attrs={"class": "form-control"}),
            "comment": forms.Textarea(attrs={"class": "form-control"}),
        }

    def clean_data_to_visit(self):
        data_to_visit = self.cleaned_data.get("data_to_visit")

        # Проверка на пустоту
        if not data_to_visit:
            raise forms.ValidationError("Пожалуйста, выберите дату посещения.")

        # Проверка на дату в прошлом
        if data_to_visit < timezone.now():
            raise forms.ValidationError("Дата посещения не может быть в прошлом.")

        return data_to_visit

    def clean_count_person(self):
        count_person = self.cleaned_data.get("count_person")

        # Проверка на то, что значение больше нуля
        if count_person <= 0:
            raise forms.ValidationError("Количество человек должно быть больше нуля.")

        return count_person


class FeedbackForm(forms.ModelForm):
    class Meta:
        model = Feedback
        fields = ["message"]
        widgets = {
            "message": forms.Textarea(
                attrs={"placeholder": "Ваше сообщение", "rows": 4}
            ),
        }
