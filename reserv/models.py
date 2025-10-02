from django.conf import settings
from django.db import models
from django.db.models import Sum


class Booking(models.Model):
    STATUS_CHOICES = [
        ("created", "Создана"),
        ("confirmed", "Подтверждена"),
        ("finished", "Завершена"),
        ("cancelled", "Отменена"),
    ]
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, null=True, blank=True
    )
    email = models.EmailField(verbose_name="Почта")
    full_name = models.CharField(max_length=200, verbose_name="Полное имя")
    phone_number = models.CharField(
        max_length=15, blank=True, null=True, verbose_name="Телефон"
    )
    count_person = models.IntegerField(verbose_name="Количество людей")
    data_to_visit = models.DateTimeField(verbose_name="Дата и время визита")
    comment = models.TextField(blank=True, null=True, verbose_name="Комментарий")
    status = models.CharField(
        max_length=10, choices=STATUS_CHOICES, default="created", verbose_name="Статус"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        permissions = [
            ("can_confirm_booking", "Can confirm bookings"),
            ("can_cancel_booking", "Can cancel bookings"),
        ]

    def __str__(self):
        return f"{self.full_name} - {self.email}"

    @classmethod
    def total_booked_count(cls, date):
        return (
            cls.objects.filter(data_to_visit__date=date).aggregate(
                total=Sum("count_person")
            )["total"]
            or 0
        )

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)


class Feedback(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    message = models.TextField(verbose_name="Сообщение")
    created_at = models.DateTimeField(auto_now_add=True)
    response = models.TextField(verbose_name="Ответ", blank=True, null=True)

    def __str__(self):
        return f"Отзыв от {self.user.username} - {self.created_at}"
