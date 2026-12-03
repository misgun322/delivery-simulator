from models import Order


class OrderService:
    def __init__(self, couriers):
        self.couriers = couriers
        self.orders = []

    def get_order(self, number):
        if number < 1 or number > len(self.orders):
            raise ValueError(f"Заказ №{number} не найден.")
        return self.orders[number - 1]

    def assign_courier(self, order, number):
        for courier in self.couriers:
            if courier.number == number:
                order.assign_courier(courier)
                return
        raise ValueError(f"Курьер №{number} не найден.")

    def choose_delivery(self, order, method, address):
        if method.needs_courier and not self.couriers:
            raise ValueError("Сейчас нет курьеров для доставки.")
        order.set_delivery(method, address)

    def place_order(self, customer, items, method, address):
        order = Order(len(self.orders) + 1, customer)
        for item in items:
            order.add_item(item)
        self.choose_delivery(order, method, address)
        if not order.items():
            raise ValueError("Для оформления нужен хотя бы один товар.")
        self.orders.append(order)
        return order
