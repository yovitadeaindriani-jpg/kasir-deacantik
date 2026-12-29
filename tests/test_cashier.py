import os
import tempfile

from models.product import Product
from models.product_catalog import ProductCatalog

from repositories.product_repository import ProductRepository
from repositories.database import DatabaseUnavailable

from validators import (
    validate_quantity,
    parse_quantity,
    validate_stock,
    validate_product_found,
)

def contoh_produk():
    return Product("P001", "Indomie", 3000, 20)


# --------------------------------------------------------------
# Test case wajib PRD §7 W12
# --------------------------------------------------------------


def test_quantity_2_berhasil():
    product = contoh_produk()

    assert product.subtotal(2) == 6000
    assert parse_quantity("2") == 2


def test_quantity_0_error():
    try:
        validate_quantity(0)

    except ValueError as error:
        assert "greater than zero" in str(error)

    else:
        raise AssertionError("quantity 0 seharusnya ditolak")


def test_stock_kurang_error():
    product = contoh_produk()

    try:
        validate_stock(product, 999)

    except ValueError as error:
        assert "Insufficient stock" in str(error)

    else:
        raise AssertionError("stock kurang seharusnya ditolak")

    # Yang penting: pemeriksaan tidak mengubah apa pun.
    assert product.stock == 20


def test_product_tidak_ditemukan_error():
    catalog = ProductCatalog()

    assert catalog.get("P999") is None

    try:
        validate_product_found(catalog.get("P999"), "P999")

    except ValueError as error:
        assert "not found" in str(error)

    else:
        raise AssertionError(
            "produk tidak dikenal seharusnya ditolak"
        )


def test_database_tidak_tersedia_ditangani():
    with tempfile.TemporaryDirectory() as folder:
        rusak = os.path.join(folder, "rusak.db")

        with open(rusak, "w") as file:
            file.write("ini bukan database")

        try:
            ProductRepository(rusak).load()

        except DatabaseUnavailable as error:
            assert "tidak dapat dibaca" in str(error)

        else:
            raise AssertionError(
                "database rusak seharusnya dilaporkan"
            )


def main():
    tests = [
        (nama, fungsi)
        for nama, fungsi in sorted(globals().items())
        if nama.startswith("test_")
    ]

    gagal = 0

    for nama, fungsi in tests:
        try:
            fungsi()
            print(f"PASS {nama}")

        except AssertionError as error:
            gagal += 1
            print(f"FAIL {nama}: {error}")

        except Exception as error:
            gagal += 1
            print(
                f"ERROR {nama}: "
                f"{type(error).__name__}: {error}"
            )

    print()
    print(f"{len(tests) - gagal}/{len(tests)} test lolos.")

    return 1 if gagal else 0


if __name__ == "__main__":
    raise SystemExit(main())
