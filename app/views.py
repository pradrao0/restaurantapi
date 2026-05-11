from django.core.cache import cache
from django_filters.rest_framework import DjangoFilterBackend

from rest_framework.generics import ListCreateAPIView, ListAPIView
from rest_framework.permissions import (
    IsAuthenticated,
    IsAuthenticatedOrReadOnly
)
from rest_framework.filters import SearchFilter, OrderingFilter
from rest_framework.exceptions import ValidationError

from .models import Restaurant, MenuItem, Order
from .serializers import (
    RestaurantSerializer,
    MenuItemSerializer,
    OrderSerializer
)
from .tasks import process_order


# -------------------------
# RESTAURANT VIEW
# -------------------------
class RestaurantView(ListCreateAPIView):

    queryset = Restaurant.objects.select_related("owner").all()

    serializer_class = RestaurantSerializer

    permission_classes = [IsAuthenticatedOrReadOnly]

    filter_backends = [SearchFilter, OrderingFilter]

    search_fields = ["name"]

    ordering_fields = ["created_at"]

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)


# -------------------------
# MENU VIEW
# -------------------------
class MenuView(ListAPIView):

    serializer_class = MenuItemSerializer

    filter_backends = [
        DjangoFilterBackend,
        SearchFilter,
        OrderingFilter
    ]

    filterset_fields = ["restaurant", "is_available"]

    search_fields = ["name"]

    ordering_fields = ["price", "created_at"]

    def get_queryset(self):

        cache_key = "menu_base_queryset"

        queryset = cache.get(cache_key)

        if queryset is None:

            queryset = (
                MenuItem.objects
                .select_related("restaurant")
                .all()
                .order_by("-id")
            )

            cache.set(cache_key, queryset, timeout=60)

        # manual filters
        price = self.request.query_params.get("price")

        price_lte = self.request.query_params.get("price_lte")

        price_gte = self.request.query_params.get("price_gte")

        price_min = self.request.query_params.get("price_min")

        price_max = self.request.query_params.get("price_max")

        if price:
            queryset = queryset.filter(price=price)

        if price_lte:
            queryset = queryset.filter(price__lte=price_lte)

        if price_gte:
            queryset = queryset.filter(price__gte=price_gte)

        if price_min and price_max:
            queryset = queryset.filter(
                price__range=(price_min, price_max)
            )

        return queryset


# -------------------------
# ORDER VIEW
# -------------------------
class OrderView(ListCreateAPIView):

    serializer_class = OrderSerializer

    permission_classes = [IsAuthenticated]

    filter_backends = [
        DjangoFilterBackend,
        OrderingFilter
    ]

    filterset_fields = ["status"]

    ordering_fields = ["created_at"]

    def get_queryset(self):

        return (
            Order.objects
            .select_related("menu_item", "user")
            .filter(user=self.request.user)
            .order_by("-id")
        )

    def perform_create(self, serializer):

        menu_item = serializer.validated_data["menu_item"]

        if not menu_item.is_available:
            raise ValidationError(
                "This item is currently unavailable"
            )

        order = serializer.save(
            user=self.request.user,
            status="pending",
            price_at_order_time=menu_item.price
        )

        # async celery task
        process_order.delay(order.id)