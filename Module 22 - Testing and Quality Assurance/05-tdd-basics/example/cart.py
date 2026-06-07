class ShoppingCart:
    def __init__(self):
        self._items = []
        self._discount = 0.0

    def add(self, name, price, quantity=1):
        self._items.append({"name": name, "price": price, "quantity": quantity})

    def apply_discount(self, percent):
        if not 0 <= percent <= 100:
            raise ValueError("Discount must be between 0 and 100")
        self._discount = percent / 100

    def total(self):
        subtotal = sum(item["price"] * item["quantity"] for item in self._items)
        return round(subtotal * (1 - self._discount), 2)

    def item_count(self):
        return sum(item["quantity"] for item in self._items)
