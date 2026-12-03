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


def read_price():
    while True:
        text = input("Цена в рублях: ").strip().replace(",", ".")
        rubles, _, cents = text.partition(".")
        if rubles.isdecimal() and len(rubles) <= 12:
            if not cents or (cents.isdecimal() and len(cents) <= 2):
                return int(rubles) * 100 + int(cents.ljust(2, "0"))
        print("Введите неотрицательную цену, например 120 или 120,50.")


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


def show_couriers(service):
    for courier in service.couriers:
        print(f"{courier.number}. {courier.name}, телефон: {courier.phone}")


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
        print("\n1. Создать заказ\n2. Мои заказы\n3. Изменить способ доставки"
              "\n6. Выход\n0. Сменить роль")
        choice = read_number("Ваш выбор: ", 0, 6)
        try:
            if choice == 0 or choice == 6:
                return choice
            if choice == 1:
                create_order(service, catalog)
            elif choice == 2:
                show_orders(service)
            elif choice == 3:
                order = service.get_order(read_number("Номер заказа: "))
                method = read_method()
                address = order.address
                if method.needs_courier and not address:
                    address = read_text("Адрес доставки: ")
                service.choose_delivery(order, method, address)
                show_order(order)
            else:
                print("Этот пункт доступен только администратору.")
        except (ValueError, sqlite3.Error) as error:
            print(f"Ошибка: {error}")


def admin_menu(service, catalog):
    while True:
        print("\n1. Добавить товар\n2. Изменить цену\n3. Показать курьеров"
              "\n4. Назначить курьера\n5. Изменить статус\n6. Показать заказы\n0. Сменить роль")
        choice = read_number("Ваш выбор: ", 0, 6)
        try:
            if choice == 0:
                return
            if choice == 1:
                name = read_text("Название товара: ")
                weight = read_number("Вес упаковки в граммах: ")
                catalog.add_product(name, weight, read_price())
                print("Товар добавлен.")
            elif choice == 2:
                show_products(catalog.products())
                number = read_number("Номер товара: ")
                catalog.change_price(number, read_price())
                print("Цена изменена.")
            elif choice == 3:
                show_couriers(service)
            elif choice == 6:
                show_orders(service)
            else:
                order = service.get_order(read_number("Номер заказа: "))
                if choice == 4:
                    if order.method is None or not order.method.needs_courier:
                        print("Для самовывоза курьер не нужен.")
                        continue
                    show_couriers(service)
                    service.assign_courier(order, read_number("Номер курьера: "))
                else:
                    statuses = order.possible_statuses()
                    if not statuses:
                        print("Этот статус уже нельзя изменить.")
                        continue
                    for number, status in enumerate(statuses, 1):
                        print(f"{number}. {status}")
                    number = read_number("Новый статус: ", 1, len(statuses))
                    order.change_status(statuses[number - 1])
                show_order(order)
        except (ValueError, OverflowError, sqlite3.Error) as error:
            print(f"Ошибка: {error}")


def run_menu(service, catalog):
    while True:
        print("\n1. Покупатель\n2. Администратор\n0. Выход")
        role = read_number("Выберите роль: ", 0, 2)
        if role == 0:
            return
        if role == 1:
            if customer_menu(service, catalog) == 6:
                return
        else:
            admin_menu(service, catalog)
