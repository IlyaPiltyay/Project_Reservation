from datetime import datetime

from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.mail import send_mail
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse, reverse_lazy
from django.utils import timezone
from django.views import View
from django.views.generic import CreateView, TemplateView
from django.views.generic.edit import DeleteView, UpdateView
from django.views.generic.list import ListView

from config import settings

from .forms import BookingForm, FeedbackForm
from .models import Booking, Feedback


class HomePageView(TemplateView):
    template_name = "home.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["bookings"] = Booking.objects.all()
        return context


class BookingCreateView(CreateView):
    model = Booking
    form_class = BookingForm
    template_name = "booking.html"
    success_url = "/reserv/"

    MAX_CAPACITY = 100

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        date_to_visit = self.request.GET.get("data_to_visit")

        if date_to_visit:
            date_to_visit = datetime.strptime(date_to_visit, "%Y-%m-%dT%H:%M")
            total_booked = Booking.total_booked_count(date_to_visit)
            available_seats = self.MAX_CAPACITY - total_booked
            context["available_seats"] = max(available_seats, 0)
            context["data_to_visit"] = date_to_visit.isoformat()
        else:
            context["available_seats"] = self.MAX_CAPACITY
            context["data_to_visit"] = ""

        return context

    def form_valid(self, form):

        if not form.is_valid():
            return self.form_invalid(form)

        booking = form.save(commit=False)
        booking.user = self.request.user if self.request.user.is_authenticated else None

        count_person = form.cleaned_data["count_person"]

        if not booking.data_to_visit:
            form.add_error(None, "Пожалуйста, выберите дату посещения.")
            return self.form_invalid(form)

        # Проверка, не находится ли дата в прошлом
        if booking.data_to_visit < timezone.now():
            form.add_error("data_to_visit", "Дата посещения не может быть в прошлом.")
            return self.form_invalid(form)

        total_booked = Booking.total_booked_count(booking.data_to_visit)
        available_seats = self.MAX_CAPACITY - total_booked

        if available_seats <= 0:
            form.add_error(None, "К сожалению, все места заняты на выбранную дату. ")
            return self.form_invalid(form)

        if count_person > available_seats:
            form.add_error(
                "count_person", f"Недоступно столько мест. Максимум: {available_seats}."
            )

            return self.form_invalid(form)

        booking.save()

        subject = "Новое бронирование!"
        message = (
            f"Вы получили новое бронирование:\n\n"
            f"Имя: {booking.full_name}\n"
            f"Email: {booking.email}\n"
            f"Телефон: {booking.phone_number}\n"
            f"Количество человек: {booking.count_person}\n"
            f"Дата визита: {booking.data_to_visit}\n"
            f"Комментарий: {booking.comment}\n"
        )
        recipient_list = ["ilya.piltyay@mail.ru"]

        try:
            send_mail(subject, message, settings.DEFAULT_FROM_EMAIL, recipient_list)
            messages.success(
                self.request, "Бронирование успешно создано! Уведомление отправлено."
            )
        except Exception as e:
            messages.error(
                self.request, f"Не удалось отправить уведомление ресторатору: {str(e)}"
            )

        return super().form_valid(form)

    def get_success_url(self):
        return reverse_lazy("reserv:home")


class BookingListView(ListView):
    model = Booking
    template_name = "booking_list.html"
    context_object_name = "bookings"

    def get_queryset(self):
        # Возвращаем только бронирования текущего пользователя
        return Booking.objects.filter(user=self.request.user).order_by("data_to_visit")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["is_restorator"] = self.request.user.groups.filter(
            name="Restorator"
        ).exists()
        return context


class BookingUpdateView(UpdateView):
    model = Booking
    form_class = BookingForm
    template_name = "booking_update.html"

    def form_valid(self, form):
        # Получаем новый email из формы
        new_email = form.cleaned_data["email"]
        current_email = self.object.email

        # Проверяем, существует ли другой аккаунт с таким email
        if new_email != current_email:  # Если email изменился
            if Booking.objects.filter(
                email=new_email
            ).exists():  # Проверка существования
                form.add_error("email", "Пользователь с таким email уже существует.")
                return self.form_invalid(form)

        # Если email не изменился или не существует конфликт, сохраняем форму
        booking = form.save()

        subject = "Ваше бронирование обновлено!"
        message = (
            f"Здравствуйте, {booking.full_name}. "
            f"Ваше бронирование на {booking.data_to_visit} "
            f"успешно обновлено."
        )
        recipient_list = [booking.email]

        try:
            send_mail(subject, message, settings.EMAIL_HOST_USER, recipient_list)
            print("Уведомление о бронировании успешно отправлено.")
        except Exception as e:
            print(f"Ошибка при отправке уведомления: {str(e)}")  # Для отладки

        messages.success(self.request, "Бронирование успешно обновлено!")
        return super().form_valid(form)

    def get_success_url(self):
        return reverse("reserv:booking_list")


class BookingDeleteView(DeleteView):
    model = Booking
    template_name = "booking_confirm_delete.html"  # Шаблон для подтверждения удаления
    success_url = reverse_lazy("reserv:booking_list")

    def delete(self, request, *args, **kwargs):
        booking = self.get_object()
        if request.user.is_authenticated and (
            request.user == booking.user or request.user.is_staff
        ):
            try:
                booking.delete()
                messages.success(request, "Бронирование успешно удалено!")
            except Exception as e:
                messages.error(request, f"Ошибка при удалении бронирования.{e}")
        else:
            messages.error(request, "У вас нет прав для удаления этого бронирования.")

        return super().delete(request, *args, **kwargs)


class ConfirmBookingView(LoginRequiredMixin, View):
    def post(self, request, booking_id):
        booking = get_object_or_404(Booking, id=booking_id)

        # Проверяем права пользователя
        if (
            request.user.has_perm("reserv.can_confirm_booking")
            or request.user.groups.filter(name="Restorator").exists()
        ):
            booking.status = "confirmed"  # Обновляем статус на "Подтверждена"
            booking.save()
            messages.success(
                request, f"Бронирование {booking.full_name} успешно подтверждено!"
            )
            send_mail(
                "Бронирование подтверждено",
                f"Уважаемый {booking.full_name}, ваше бронирование на {booking.data_to_visit} подтверждено.",
                settings.DEFAULT_FROM_EMAIL,  # Отправитель
                [booking.email],  # Получатель
                fail_silently=False,
            )

        else:
            messages.error(
                request, "У вас нет прав для подтверждения этого бронирования."
            )

        return redirect("reserv:booking_list")


class CancelBookingView(View):
    template_name = "restaurant_booking_list.html"  # Укажите свой шаблон

    def get_context_data(self, booking):
        # Проверяем, является ли пользователь ресторатором
        is_restaurator = self.request.user.groups.filter(name="Restorator").exists()
        return {
            "booking": booking,
            "is_restaurator": is_restaurator,
        }

    def post(self, request, booking_id):
        # Получаем бронирование по его ID
        booking = get_object_or_404(Booking, id=booking_id)

        # Проверяем, может ли пользователь отменить бронирование
        is_restaurator = request.user.groups.filter(name="Restorator").exists()

        if booking.user != request.user and not is_restaurator:
            # Сообщаем об ошибке, если пользователь не может отменить это бронирование
            messages.error(request, "Вы не можете отменить это бронирование.")
            return redirect(
                "reserv:booking_list"
            )  # Перенаправляем на список бронирований

        # Изменяем статус на отмененное
        booking.status = "cancelled"
        booking.save()  # Сохраняем изменения
        send_mail(
            "Бронирование успешно отменено",
            f"Уважаемый {booking.full_name}, ваше бронирование на {booking.data_to_visit} отменено.",
            settings.DEFAULT_FROM_EMAIL,  # Отправитель
            [booking.email],  # Получатель
            fail_silently=False,
        )

        messages.success(request, "Бронирование успешно отменено.")
        return redirect("reserv:booking_list")  # Перенаправляем пользователя

    def get(self, request, booking_id):
        # Получаем бронирование по его ID для отображения
        booking = get_object_or_404(Booking, id=booking_id)

        # Получаем контекст для шаблона
        context = self.get_context_data(booking)

        return render(request, self.template_name, context)


class RestaurantBookingListView(LoginRequiredMixin, ListView):
    model = Booking
    template_name = "restaurant_booking_list.html"
    context_object_name = "bookings"

    def get_queryset(self):
        # Возвращаем все бронирования для рестораторов
        return Booking.objects.all().order_by("data_to_visit")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["is_restorator"] = self.request.user.groups.filter(
            name="Restorator"
        ).exists()
        return context


class FeedbackView(View):
    template_name = "feedback.html"

    def get(self, request):
        form = FeedbackForm()
        feedbacks = Feedback.objects.filter(user=request.user)
        return render(
            request, self.template_name, {"form": form, "feedbacks": feedbacks}
        )

    def post(self, request):
        form = FeedbackForm(request.POST)
        if form.is_valid():
            feedback = form.save(commit=False)
            feedback.user = request.user
            feedback.save()

            subject = "Новый отзыв!"
            formatted_date = feedback.created_at.strftime("%m.%d.%Y")
            message = (
                f"Вы получили новый отзыв от:\n\n"
                f"Имя: {feedback.user.get_full_name() or feedback.user.email}\n"
                f"Комментарий: {feedback.message}\n"
                f"Дата: {formatted_date}\n"
            )
            recipient_list = ["ilya.piltyay@mail.ru"]

            try:
                send_mail(subject, message, settings.DEFAULT_FROM_EMAIL, recipient_list)
                messages.success(request, "Ваше сообщение успешно отправлено!")
            except Exception as e:
                messages.error(
                    request, f"Не удалось отправить уведомление ресторатору: {str(e)}"
                )

            return redirect("reserv:feedback")

        return render(request, self.template_name, {"form": form})


class AllFeedbackView(View):
    template_name = "all_feedback.html"

    def get(self, request):
        is_restorator = (
            request.user.groups.filter(name="Restorator").exists()
            if request.user.is_authenticated
            else False
        )

        if not is_restorator:
            messages.error(request, "У вас нет прав для доступа к этой странице.")
            return redirect("reserv:home")

        feedbacks = Feedback.objects.all()
        return render(
            request,
            self.template_name,
            {"feedbacks": feedbacks, "is_restorator": is_restorator},
        )

    def post(self, request, feedback_id):
        feedback = get_object_or_404(Feedback, id=feedback_id)
        response_text = request.POST.get("response")

        if response_text:
            feedback.response = response_text
            feedback.save()

            # Отправка уведомления пользователю
            subject = "Ответ на ваш отзыв"
            message = (
                f"Здравствуйте, {feedback.user.get_full_name() or feedback.user.email}!\n\n"
                f"Вы получили ответ на ваш отзыв:\n\n"
                f"Ваши комментарии: {feedback.message}\n"
                f"Ответ ресторана: {feedback.response}\n\n"
                f"Спасибо, что воспользовались нашими услугами!"
            )
            recipient_list = [
                feedback.user.email
            ]  # Получаем email пользователя, который оставил отзыв

            try:
                send_mail(subject, message, settings.DEFAULT_FROM_EMAIL, recipient_list)
                messages.success(
                    request, "Ответ успешно отправлен и пользователь уведомлен!"
                )
            except Exception as e:
                messages.error(
                    request,
                    f"Ответ был отправлен, но не удалось уведомить пользователя: {str(e)}",
                )
            else:
                messages.error(request, "Ответ не может быть пустым.")

            return redirect("reserv:all_feedback")
