import sqlite3
from pathlib import Path

from catalog import Catalog


def main():
    database = sqlite3.connect(Path(__file__).with_name("catalog.db"))
    try:
        catalog = Catalog(database)
        for product in catalog.products():
            rubles, kopecks = divmod(product.price, 100)
            print(f"{product.number}. {product.name} — {product.weight} г — {rubles}.{kopecks:02d} руб.")
    finally:
        database.close()


if __name__ == "__main__":
    main()
