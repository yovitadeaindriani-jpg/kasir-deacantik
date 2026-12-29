
"""
Koneksi database — Minggu 09.

Satu-satunya tempat yang tahu bahwa databasenya kebetulan SQLite.
"""

import sqlite3
from contextlib import closing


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
    connection = sqlite3.connect(path)
    connection.row_factory = sqlite3.Row
    return connection


def create_schema():
    """Membuat tabel database berdasarkan file schema.sql."""
    try:
        with open(SCHEMA_PATH, "r", encoding="utf-8") as file:
            schema = file.read()

        with closing(get_connection(DATABASE_PATH)) as connection:
            connection.executescript(schema)

    except (sqlite3.Error, OSError) as error:
        raise DatabaseUnavailable(
            f"Database tidak dapat disiapkan ({error})."
        ) from error
