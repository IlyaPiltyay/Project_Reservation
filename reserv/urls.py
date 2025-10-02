from django.urls import path

from .views import (AllFeedbackView, BookingCreateView, BookingDeleteView,
                    BookingListView, BookingUpdateView, CancelBookingView,
                    ConfirmBookingView, FeedbackView, HomePageView,
                    RestaurantBookingListView)

app_name = "reserv"

urlpatterns = [
    path("", HomePageView.as_view(), name="home"),  # Главная страница
    path(
        "booking/", BookingCreateView.as_view(), name="booking"
    ),  # Страница бронирования
    path(
        "booking/list/", BookingListView.as_view(), name="booking_list"
    ),  # Список всех бронирований
    path(
        "booking/update/<int:pk>/", BookingUpdateView.as_view(), name="booking_update"
    ),  # Обновление бронирования
    path(
        "bookings/<int:pk>/delete/", BookingDeleteView.as_view(), name="booking_delete"
    ),  # Удаление бронирования
    path(
        "bookings/confirm/<int:booking_id>/",
        ConfirmBookingView.as_view(),
        name="confirm_booking",
    ),  # Подтверждение
    path(
        "bookings/cancel/<int:booking_id>/",
        CancelBookingView.as_view(),
        name="cancel_booking",
    ),  # Отмена брони
    path(
        "restaurant/bookings/",
        RestaurantBookingListView.as_view(),
        name="restaurant_booking_list",
    ),
    path("feedback/", FeedbackView.as_view(), name="feedback"),
    path("all-feedback/", AllFeedbackView.as_view(), name="all_feedback"),
    path(
        "all-feedback/<int:feedback_id>/",
        AllFeedbackView.as_view(),
        name="all_feedback_response",
    ),
]
