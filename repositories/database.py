
"""
Koneksi database — Minggu 09.

Satu-satunya tempat yang tahu bahwa databasenya kebetulan SQLite.
"""

import sqlite3


DATABASE_PATH = "data/cashier.db"
SCHEMA_PATH = "data/schema.sql"


class DatabaseUnavailable(Exception):
    """
    Database tidak dapat dipakai: belum dibuat, rusak, atau terkunci.

    Dibuat sendiri supaya pemanggil tidak perlu mengenal sqlite3.
    Bila suatu saat pindah ke MySQL, hanya lapisan ini yang berubah.
    """
    pass


def get_connection(path=DATABASE_PATH):
    """Membuat koneksi ke database SQLite."""
    return sqlite3.connect(path)


class ProductRepository:
    def __init__(self, path=DATABASE_PATH):
        self.path = path

    def load(self):
        products = []

        try:
            with get_connection(self.path) as connection:
                rows = connection.execute(
                    "SELECT code, name, price, stock FROM products"
                ).fetchall()

        except sqlite3.Error as error:
            # Tabel belum ada, file rusak, atau database terkunci.
            # Sama semangatnya dengan FileNotFoundError di Minggu 07:
            # kegagalan dilaporkan, program tidak dihentikan paksa.
            raise DatabaseUnavailable(
                f"Database tidak dapat dibaca ({error})."
            ) from None

        for row in rows:
            # Kolom INTEGER sudah bertipe int, tidak perlu int() manual
            # seperti pada csv.DictReader.
            products.append(row)

        return products
