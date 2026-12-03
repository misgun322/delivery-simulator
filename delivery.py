class DeliveryMethod:
    def calculate_cost(self, order):
        raise NotImplementedError


class StandardDelivery(DeliveryMethod):
    name = "Стандартная доставка"
    hours = 48
    needs_courier = True

    def calculate_cost(self, order):
        if order.items_total() >= 300000:
            return 0
        return 30000


class ExpressDelivery(DeliveryMethod):
    name = "Экспресс-доставка"
    hours = 12
    needs_courier = True

    def calculate_cost(self, order):
        packages = 0
        for item in order.items():
            packages += item.quantity
        return 50000 + 3000 * max(0, packages - 1)


class PickupDelivery(DeliveryMethod):
    name = "Самовывоз"
    hours = 2
    needs_courier = False

    def calculate_cost(self, order):
        return 0
