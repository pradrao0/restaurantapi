from decimal import Decimal

from rest_framework import serializers

from .models import Restaurant, MenuItem, Order


# Restaurant Serializer
class RestaurantSerializer(serializers.ModelSerializer):

    owner = serializers.ReadOnlyField(source="owner.username")

    class Meta:
        model = Restaurant
        fields = "__all__"
        read_only_fields = ["owner", "created_at"]

    def validate_name(self, value):
        value = value.strip()

        if not value:
            raise serializers.ValidationError(
                "Restaurant name cannot be empty"
            )

        if len(value) < 3:
            raise serializers.ValidationError(
                "Restaurant name too short"
            )

        return value


# Menu Item Serializer
class MenuItemSerializer(serializers.ModelSerializer):

    restaurant_name = serializers.ReadOnlyField(
        source="restaurant.name"
    )

    class Meta:
        model = MenuItem

        fields = "__all__"

        read_only_fields = ["created_at"]

    def validate_name(self, value):
        value = value.strip()

        if not value:
            raise serializers.ValidationError(
                "Menu item name cannot be empty"
            )

        return value

    def validate_price(self, value):

        if value <= Decimal("0"):
            raise serializers.ValidationError(
                "Price must be greater than 0"
            )

        if value > Decimal("10000"):
            raise serializers.ValidationError(
                "Price is too high"
            )

        return value


# Order Serializer
class OrderSerializer(serializers.ModelSerializer):

    user = serializers.ReadOnlyField(
        source="user.username"
    )

    menu_item_name = serializers.ReadOnlyField(
        source="menu_item.name"
    )

    total_price = serializers.SerializerMethodField()

    class Meta:
        model = Order

        fields = "__all__"

        read_only_fields = [
            "user",
            "created_at",
            "price_at_order_time"
        ]

    def validate_quantity(self, value):

        if value <= 0:
            raise serializers.ValidationError(
                "Quantity must be at least 1"
            )

        if value > 50:
            raise serializers.ValidationError(
                "Too many items in one order"
            )

        return value

    def validate(self, attrs):

        menu_item = attrs.get("menu_item")

        if not menu_item.is_available:
            raise serializers.ValidationError(
                {
                    "menu_item":
                    "This item is currently unavailable"
                }
            )

        return attrs

    def get_total_price(self, obj):
        return obj.price_at_order_time * obj.quantity