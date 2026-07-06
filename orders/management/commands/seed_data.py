from django.contrib.auth.models import User
from django.core.management.base import BaseCommand

from orders.models import MenuItem, Restaurant


class Command(BaseCommand):
    help = "Create demo users, restaurants, and menu items."

    def handle(self, *args, **options):
        admin, _ = User.objects.get_or_create(username="admin", defaults={"email": "admin@foogie.test"})
        admin.is_staff = True
        admin.is_superuser = True
        admin.set_password("Admin@12345")
        admin.save()

        customer, _ = User.objects.get_or_create(username="customer", defaults={"email": "customer@foogie.test"})
        customer.set_password("Customer@123")
        customer.save()

        restaurants = [
            ("Foodie Kitchen", "Fresh meals delivered fast", 25, 4.8),
            ("Pizza Street", "Cheesy slices and party combos", 30, 4.6),
            ("Burger Hub", "Loaded burgers and crispy sides", 20, 4.7),
            ("Biryani Bowl", "Slow-cooked spice bowls", 35, 4.9),
        ]
        restaurant_map = {}
        for name, tagline, delivery_time, rating in restaurants:
            restaurant, _ = Restaurant.objects.update_or_create(
                name=name,
                defaults={"tagline": tagline, "delivery_time": delivery_time, "rating": rating},
            )
            restaurant_map[name] = restaurant

        items = [
            ("Foodie Kitchen", "Garden Fresh Salad", "Crisp greens, corn, cherry tomato, and house dressing.", "burger", 129, True),
            ("Foodie Kitchen", "Masala Fries", "Golden fries tossed with Foodie spice mix.", "burger", 99, False),
            ("Pizza Street", "Margherita Pizza", "Classic cheese pizza with tomato basil sauce.", "pizza", 249, True),
            ("Pizza Street", "Paneer Tikka Pizza", "Smoky paneer, peppers, onion, and mozzarella.", "pizza", 329, True),
            ("Burger Hub", "Crunchy Veg Burger", "Crispy patty, lettuce, cheese, and signature sauce.", "burger", 179, True),
            ("Burger Hub", "Double Cheese Burger", "Two patties, extra cheese, pickles, and soft bun.", "burger", 259, False),
            ("Biryani Bowl", "Hyderabadi Biryani", "Fragrant basmati rice layered with rich masala.", "biryani", 299, True),
            ("Biryani Bowl", "Paneer Dum Biryani", "Paneer cubes, saffron rice, raita, and salan.", "biryani", 279, False),
            ("Foodie Kitchen", "Chocolate Lava Cake", "Warm chocolate cake with a molten center.", "dessert", 149, True),
            ("Foodie Kitchen", "Mint Cooler", "Refreshing mint, lime, and soda.", "drink", 89, False),
        ]
        for restaurant_name, name, description, category, price, popular in items:
            MenuItem.objects.update_or_create(
                restaurant=restaurant_map[restaurant_name],
                name=name,
                defaults={
                    "description": description,
                    "category": category,
                    "price": price,
                    "is_popular": popular,
                },
            )

        self.stdout.write(self.style.SUCCESS("Foodie demo data created."))
