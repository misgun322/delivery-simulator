class Product:
    def __init__(self, number, name, weight, price):
        self.number = number
        self.name = name
        self.weight = weight
        self.price = price


class Catalog:
    def __init__(self, database):
        self.database = database
        with database:
            database.execute(
                """CREATE TABLE IF NOT EXISTS products (
                    id INTEGER PRIMARY KEY,
                    name TEXT NOT NULL,
                    weight INTEGER NOT NULL,
                    price INTEGER NOT NULL,
                    UNIQUE (name, weight)
                )"""
            )
            if database.execute("SELECT id FROM products LIMIT 1").fetchone() is None:
                database.executemany(
                    "INSERT OR IGNORE INTO products (name, weight, price) VALUES (?, ?, ?)",
                    [
                        ("Куриное филе", 500, 32000),
                        ("Рис", 900, 15500),
                        ("Молоко", 1000, 11000),
                        ("Хлеб", 400, 6500),
                        ("Яблоки", 1000, 18000),
                        ("Сыр", 200, 21000),
                    ],
                )

    def products(self):
        products = []
        for number, name, weight, price in self.database.execute(
            "SELECT id, name, weight, price FROM products ORDER BY id"
        ):
            products.append(Product(number, name, weight, price))
        return products

    def product(self, number):
        row = self.database.execute(
            "SELECT id, name, weight, price FROM products WHERE id = ?", (number,)
        ).fetchone()
        if row is None:
            return None
        return Product(row[0], row[1], row[2], row[3])

    def add_product(self, name, weight, price):
        name = name.strip()
        if not name:
            raise ValueError("Введите название товара.")
        if weight < 1 or price < 0:
            raise ValueError("Вес должен быть положительным, цена не ниже нуля.")
        with self.database:
            names = self.database.execute("SELECT name FROM products WHERE weight = ?", (weight,))
            for existing_name, in names:
                if existing_name.casefold() == name.casefold():
                    raise ValueError("Товар с таким названием и весом уже есть.")
            self.database.execute(
                "INSERT INTO products (name, weight, price) VALUES (?, ?, ?)",
                (name, weight, price),
            )

    def change_price(self, number, price):
        if price < 0:
            raise ValueError("Цена не может быть отрицательной.")
        with self.database:
            result = self.database.execute(
                "UPDATE products SET price = ? WHERE id = ?", (price, number)
            )
            if result.rowcount == 0:
                raise ValueError("Выберите номер товара из каталога.")
