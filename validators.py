
"""
Validator — Minggu 12.

Aturan yang berlaku di mana pun, tidak peduli datanya datang dari
CLI, dari GUI Minggu 13, atau dari test.

Validator melempar ValueError berisi pesan yang layak dibaca pengguna,
bukan mencetak sendiri. Yang tahu cara menampilkan pesan adalah
antarmuka, bukan aturan.
"""


def validate_quantity(quantity):
    if quantity <= 0:
        raise ValueError("Quantity must be greater than zero")

    return quantity


def parse_quantity(text):
    """Ubah teks masukan menjadi quantity yang sudah tervalidasi.

    Sampai Minggu 11, int(input(...)) dipanggil langsung sehingga
    masukan 'abc' menghentikan program. Di sini kegagalannya diubah
    menjadi pesan yang bisa ditangani pemanggil.
    """
    try:
        quantity = int(text)
    except ValueError:
        # from None: sembunyikan traceback int() yang tidak berguna
        # bagi pengguna, ganti dengan pesan yang jelas.
        raise ValueError("Quantity must be a number") from None

    return validate_quantity(quantity)


def validate_stock(product, quantity):
    if quantity > product.stock:
        raise ValueError(
            f"Insufficient stock for {product.name}: "
            f"available {product.stock}, requested {quantity}"
        )

    return quantity


def validate_product_found(product, code):
    if product is None:
        raise ValueError(f"Product '{code}' not found")

    return product
