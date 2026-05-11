from django.urls import path

from .views import (
    RestaurantView,
    MenuView,
    OrderView,
)


urlpatterns = [

    path(
        "restaurants/",
        RestaurantView.as_view(),
        name="restaurant-list-create"
    ),

    path(
        "menu/",
        MenuView.as_view(),
        name="menu-list"
    ),

    path(
        "orders/",
        OrderView.as_view(),
        name="order-list-create"
    ),
]