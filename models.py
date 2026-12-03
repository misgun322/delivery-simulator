class Customer:
    def __init__(self, name, phone):
        if not name.strip() or not phone.strip():
            raise ValueError("Укажите имя и телефон клиента.")
        self.name = name.strip()
        self.phone = phone.strip()


class Courier:
    def __init__(self, number, name, phone):
        self.number = number
        self.name = name
        self.phone = phone


class OrderItem:
    def __init__(self, name, quantity, price):
        if not name.strip() or type(quantity) is not int or quantity < 1:
            raise ValueError("Укажите товар и положительное целое количество.")
        if type(price) is not int or price < 0:
            raise ValueError("Цена в копейках должна быть целым числом от нуля.")
        self.name = name
        self.quantity = quantity
        self.price = price

    def total(self):
        return self.quantity * self.price


NEW = "Новый"
CONFIRMED = "Подтверждён"
IN_DELIVERY = "В доставке"
READY = "Готов к самовывозу"
DONE = "Выполнен"
CANCELLED = "Отменён"


class Order:
    def __init__(self, number, customer):
        self.number = number
        self.customer = customer
        self.address = ""
        self.method = None
        self._items = []
        self._courier = None
        self._status = NEW

    def items(self):
        return self._items.copy()

    def courier(self):
        return self._courier

    def status(self):
        return self._status

    def items_total(self):
        total = 0
        for item in self._items:
            total += item.total()
        return total

    def add_item(self, item):
        if self._status != NEW:
            raise ValueError("Добавлять товары можно только в новый заказ.")
        if not isinstance(item, OrderItem):
            raise ValueError("Добавьте позицию заказа.")
        self._items.append(item)

    def set_delivery(self, method, address):
        if self._status not in [NEW, CONFIRMED]:
            raise ValueError("Доставку можно изменить только до отправки или выдачи.")
        address = address.strip()
        if method.needs_courier and not address:
            raise ValueError("Для курьерской доставки нужен адрес.")
        self.method = method
        if method.needs_courier:
            self.address = address
        else:
            self.address = ""
            self._courier = None

    def assign_courier(self, courier):
        if self._status not in [NEW, CONFIRMED]:
            raise ValueError("Курьера можно назначить только до отправки.")
        if self.method is None or not self.method.needs_courier:
            raise ValueError("Сначала выберите курьерскую доставку.")
        if not isinstance(courier, Courier):
            raise ValueError("Выберите курьера.")
        self._courier = courier

    def possible_statuses(self):
        if self._status == NEW:
            return [CONFIRMED, CANCELLED]
        if self._status == CONFIRMED:
            if self.method.needs_courier:
                return [IN_DELIVERY, CANCELLED]
            return [READY, CANCELLED]
        if self._status in [READY, IN_DELIVERY]:
            return [DONE]
        return []

    def change_status(self, status):
        if status not in self.possible_statuses():
            raise ValueError("Недопустимый переход статуса.")
        if status == CONFIRMED and (not self._items or self.method is None):
            raise ValueError("Для подтверждения нужны товары и способ доставки.")
        if status == IN_DELIVERY and self._courier is None:
            raise ValueError("Перед отправкой назначьте курьера.")
        self._status = status
