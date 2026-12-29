
from models.product_catalog import ProductCatalog
from repositories.order_repository import OrderRepository
from repositories.product_repository import ProductRepository
from repositories.database import (
    DATABASE_PATH,
    create_schema,
    DatabaseUnavailable,
)
from services.action_history import ActionHistory
from services.order_queue import OrderQueue
from models.product import Product
from models.order import Order
from services.cart_service import Cart

from validators import (
    validate_product_found,
    parse_quantity,
)


class Batalkan(Exception):
    """Menandai bahwa pengguna membatalkan proses input."""
    pass


def judul(teks):
    print()
    print("---", teks, "---")


MENU = """
=========================
   SIMPLE CASHIER
=========================

1. Product List
2. Search Product
3. Add to Cart
4. View Cart
5. Checkout
6. Order Queue
0. Exit
"""


BELUM_TERSEDIA = "Belum tersedia. Menu ini diaktifkan pada Minggu 11."


def show_menu():
    print(MENU)


def format_product(product):
    return (
        f"{product.code:6} "
        f"{product.name:15} "
        f"{product.price:>7} "
        f"{product.stock:>6}"
    )


def show_header():
    print(f"{'CODE':6} {'NAME':15} {'PRICE':>7} {'STOCK':>6}")
    print("-" * 37)


def show_products(catalog):
    products = catalog.all()

    if not products:
        print("Katalog kosong.")
        return

    show_header()

    for product in products:
        print(format_product(product))


# FUNGSI YANG DITAMBAHKAN
def load_catalog(product_repository):
    """Memuat produk dari database ke ProductCatalog."""

    catalog = ProductCatalog()
    products = product_repository.load()

    for product in products:
        catalog.add(product)

    return catalog


# FUNGSI YANG DITAMBAHKAN
def show_order_queue(order_repository):
    """Menampilkan order yang tersimpan di database."""

    orders = order_repository.load()

    if not orders:
        print("Belum ada order.")
        return

    print("\n=== ORDER QUEUE ===")

    for order in orders:
        print(f"\nOrder ID : {order['order_id']}")
        print(f"Status   : {order['status']}")
        print(f"Total    : Rp{order['total']:,}")

        print("Item:")
        for item in order["items"]:
            print(f"  - {item['code']} x{item['quantity']}")


def search_product(catalog):
    keyword = input("Kata kunci: ").strip()

    if not keyword:
        print("Kata kunci kosong.")
        return

    results = catalog.search(keyword)

    if not results:
        print(f"Tidak ada produk yang cocok dengan '{keyword}'.")
        return

    show_header()

    for product in results:
        print(format_product(product))


def tanya(prompt):
    """input() yang mengubah Ctrl+D menjadi batal, bukan traceback."""
    try:
        return input(prompt).strip()
    except (EOFError, KeyboardInterrupt):
        raise Batalkan() from None


def add_to_cart(catalog, cart):
    code = tanya("Kode produk: ").upper()

    try:
        product = validate_product_found(catalog.get(code), code)
        quantity = parse_quantity(tanya("Jumlah: "))

    except ValueError as error:
        # Seluruh aturan melempar ValueError, jadi satu penangkap cukup.
        print(f"Gagal: {error}")
        return

    cart.add(product, quantity)
    print(f"{product.name} x{quantity} masuk keranjang.")


def view_cart(cart):
    if cart.is_empty():
        print("Keranjang masih kosong.")
        return

    print(f"{'NAME':15} {'QTY':>4} {'SUBTOTAL':>10}")
    print("-" * 31)

    for item in cart.items:
        print(
            f"{item.product.name:15} "
            f"{item.quantity:>4} "
            f"{item.subtotal():>10}"
        )

    print("-" * 31)
    print(f"{'TOTAL':15} {'':>4} {cart.total():>10}")


def checkout(cart, catalog, product_repository, order_repository, queue):
    if cart.is_empty():
        print("Keranjang masih kosong. Tidak ada yang bisa di-checkout.")
        return

    # Periksa seluruh item lebih dulu, baru ubah apa pun.
    # Tanpa ini, kegagalan pada item ketiga akan menyisakan stock
    # item pertama dan kedua yang sudah terlanjur berkurang.
    for item in cart.items:
        if item.quantity > item.product.stock:
            print(
                f"Checkout dibatalkan: {item.product.name} - "
                f"stock {item.product.stock}, diminta {item.quantity}."
            )
            return

    # Baru sekarang state diubah, lewat model — bukan assignment langsung.
    for item in cart.items:
        item.product.reduce_stock(item.quantity)

    order = Order(
        order_repository.next_order_id(),
        list(cart.items),
        cart.total(),
    )

    queue.enqueue(order)
    order_repository.save(queue.dequeue())

    product_repository.save(catalog.all())

    print(f"Order {order.order_id} dibuat. Total {order.total}.")
    print(f"{order.item_count()} item masuk antrean.")

    cart.clear()


def main():
    # Inisialisasi database
    create_schema()

    product_repository = ProductRepository()
    order_repository = OrderRepository()

    catalog = load_catalog(product_repository)

    # Inisialisasi keranjang dan antrean
    cart = Cart()
    queue = OrderQueue()

    while True:
        show_menu()

        try:
            choice = input("Choose: ").strip()

        except (EOFError, KeyboardInterrupt):
            # Ctrl+D atau Ctrl+C tetap keluar dengan rapi.
            print("\nSampai jumpa.")
            return

        try:
            if choice == "1":
                show_products(catalog)

            elif choice == "2":
                search_product(catalog)

            elif choice == "3":
                add_to_cart(catalog, cart)

            elif choice == "4":
                view_cart(cart)

            elif choice == "5":
                checkout(
                    cart,
                    catalog,
                    product_repository,
                    order_repository,
                    queue,
                )

            elif choice == "6":
                show_order_queue(order_repository)

            elif choice == "0":
                print("Sampai jumpa.")
                return

            else:
                print(
                    f"Pilihan '{choice}' tidak dikenal. "
                    "Masukkan angka 0-6."
                )

        except Batalkan:
            # Ctrl+D di tengah prompt membatalkan menu itu saja,
            # bukan menghentikan aplikasi.
            print("\nDibatalkan.")

        except DatabaseUnavailable as error:
            print(f"Gagal: {error}")


if __name__ == "__main__":
    main()
