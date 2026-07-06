from django.contrib import admin

from .models import ContactMessage, MenuItem, Order, OrderItem, Restaurant, TableBooking


class MenuItemInline(admin.TabularInline):
    model = MenuItem
    extra = 0


@admin.register(Restaurant)
class RestaurantAdmin(admin.ModelAdmin):
    list_display = ("name", "delivery_time", "rating")
    search_fields = ("name", "tagline")
    inlines = [MenuItemInline]


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ("menu_item", "quantity", "price")


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "status", "total", "created_at")
    list_filter = ("status", "created_at")
    search_fields = ("user__username", "full_name", "phone")
    inlines = [OrderItemInline]


@admin.register(MenuItem)
class MenuItemAdmin(admin.ModelAdmin):
    list_display = ("name", "restaurant", "category", "price", "is_popular")
    list_filter = ("category", "is_popular", "restaurant")
    search_fields = ("name", "description")


@admin.register(TableBooking)
class TableBookingAdmin(admin.ModelAdmin):
    list_display = ("name", "phone", "guests", "date", "time", "created_at")
    search_fields = ("name", "email", "phone")
    list_filter = ("date", "guests")


@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ("subject", "name", "email", "created_at")
    search_fields = ("subject", "name", "email", "message")
