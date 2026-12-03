import sqlite3

from delivery import ExpressDelivery, PickupDelivery, StandardDelivery
from models import Customer, OrderItem


def read_number(prompt, minimum=1, maximum=None):
    while True:
        try:
            number = int(input(prompt))
            if number >= minimum and (maximum is None or number <= maximum):
                return number
        except ValueError:
            pass
        if maximum is None:
            print(f"Введите целое число от {minimum}.")
        else:
            print(f"Введите число от {minimum} до {maximum}.")


def read_text(prompt):
    while True:
        text = input(prompt).strip()
        if text:
            return text
        print("Поле не может быть пустым.")


def money(cents):
    return f"{cents // 100}.{cents % 100:02d} руб."


def show_order(order):
    print(f"Заказ №{order.number} — {order.status()}")
    print(f"Клиент: {order.customer.name}, телефон: {order.customer.phone}")
    print(f"Адрес: {order.address or 'не требуется'}")
    for item in order.items():
        print(f"{item.name}: {item.quantity} × {money(item.price)} = {money(item.total())}")
    total = order.items_total()
    print(f"Товары: {money(total)}")
    if order.method is not None:
        cost = order.method.calculate_cost(order)
        total += cost
        print(f"Способ доставки: {order.method.name}")
        print(f"Доставка: {money(cost)}, срок: {order.method.hours} ч.")
    courier = order.courier()
    if courier is not None:
        print(f"Курьер: {courier.name}, телефон: {courier.phone}")
    print(f"Итого: {money(total)}")


def show_orders(service):
    if not service.orders:
        print("Заказов пока нет.")
    for order in service.orders:
        show_order(order)


def read_method():
    methods = [StandardDelivery(), ExpressDelivery(), PickupDelivery()]
    for number, method in enumerate(methods, 1):
        print(f"{number}. {method.name}")
    return methods[read_number("Способ доставки: ", 1, len(methods)) - 1]


def show_products(products):
    for product in products:
        print(f"{product.number}. {product.name} — {product.weight} г — {money(product.price)}")


def create_order(service, catalog):
    products = catalog.products()
    items = []
    while True:
        show_products(products)
        print("0. Оформить заказ или вернуться, если корзина пуста")
        number = read_number("Номер товара: ", 0, products[-1].number)
        if number == 0:
            break
        product = catalog.product(number)
        if product is None:
            print("Такого номера в каталоге нет.")
            continue
        name = f"{product.name} ({product.weight} г)"
        quantity = read_number("Количество упаковок: ")
        add_to_basket(items, name, quantity, product.price)
        print(f"В корзине: {name}")
    if not items:
        return
    method = read_method()
    customer = Customer(read_text("Имя клиента: "), read_text("Телефон клиента: "))
    address = read_text("Адрес доставки: ") if method.needs_courier else ""
    show_order(service.place_order(customer, items, method, address))


def add_to_basket(items, name, quantity, price):
    for item in items:
        if item.name == name:
            item.quantity += quantity
            return
    items.append(OrderItem(name, quantity, price))


def customer_menu(service, catalog):
    while True:
        print("\n1. Создать заказ\n2. Мои заказы\n3. Изменить способ доставки\n0. Выход")
        choice = read_number("Ваш выбор: ", 0, 3)
        if choice == 0:
            return
        try:
            if choice == 1:
                create_order(service, catalog)
            elif choice == 2:
                show_orders(service)
            else:
                order = service.get_order(read_number("Номер заказа: "))
                method = read_method()
                address = order.address
                if method.needs_courier and not address:
                    address = read_text("Адрес доставки: ")
                service.choose_delivery(order, method, address)
                show_order(order)
        except (ValueError, sqlite3.Error) as error:
            print(f"Ошибка: {error}")
