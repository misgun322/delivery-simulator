import sqlite3
from pathlib import Path

from catalog import Catalog
from console import customer_menu
from models import Courier
from order_service import OrderService


def main():
    couriers = [
        Courier(1, "Алексей", "+7 (000) 000-00-01"),
        Courier(2, "Мария", "+7 (000) 000-00-02"),
        Courier(3, "Иван", "+7 (000) 000-00-03"),
    ]
    try:
        database = sqlite3.connect(Path(__file__).with_name("catalog.db"))
        try:
            customer_menu(OrderService(couriers), Catalog(database))
        finally:
            database.close()
    except sqlite3.Error as error:
        print(f"Ошибка каталога: {error}")
    except (EOFError, KeyboardInterrupt):
        print()
    print("Работа завершена.")


if __name__ == "__main__":
    main()
