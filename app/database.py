"""SQLite persistence and atomic inventory/order operations for KuralConnect."""

from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterator, Optional

from app.config import DB_PATH, DEFAULT_DELIVERY_INFO, DEFAULT_VENDOR_NAME
from app.models import InventoryConfirmRequest, OrderCreateRequest, OrderRecord, ProductState


class InsufficientStockError(ValueError):
    """Raised when requested order quantity exceeds live stock."""


class PriceBelowMinimumError(ValueError):
    """Raised when requested order unit price is below the vendor's floor."""


class NotFoundError(LookupError):
    """Raised when a product or record does not exist."""


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def compute_effective_price(listed_price: float, min_price: float, discount_pct: int, dead_hour_active: bool) -> float:
    if not dead_hour_active or discount_pct <= 0:
        return round(listed_price, 2)
    discounted = round(listed_price * (1.0 - discount_pct / 100.0), 2)
    return round(max(min_price, discounted), 2)


class Database:
    """Lightweight SQLite store with explicit atomic transactions."""

    def __init__(self, db_path: Path = DB_PATH) -> None:
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_schema()
        self._seed_default_product()

    @contextmanager
    def _connect(self, immediate: bool = False) -> Iterator[sqlite3.Connection]:
        conn = sqlite3.connect(str(self.db_path), timeout=15.0, isolation_level=None)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON;")
        conn.execute("PRAGMA journal_mode = WAL;")
        try:
            if immediate:
                conn.execute("BEGIN IMMEDIATE;")
            yield conn
            if immediate:
                conn.execute("COMMIT;")
        except Exception:
            if immediate:
                conn.execute("ROLLBACK;")
            raise
        finally:
            conn.close()

    def _init_schema(self) -> None:
        with self._connect(immediate=True) as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS products (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    vendor_name TEXT NOT NULL,
                    product_name TEXT NOT NULL,
                    quantity INTEGER NOT NULL CHECK(quantity >= 0),
                    unit TEXT NOT NULL,
                    listed_price REAL NOT NULL CHECK(listed_price > 0),
                    min_price REAL NOT NULL CHECK(min_price > 0),
                    availability TEXT NOT NULL,
                    delivery_info TEXT NOT NULL,
                    promo_message TEXT NOT NULL DEFAULT '',
                    dead_hour_active INTEGER NOT NULL DEFAULT 0,
                    dead_hour_discount_pct INTEGER NOT NULL DEFAULT 0,
                    original_transcript TEXT NOT NULL DEFAULT '',
                    is_active INTEGER NOT NULL DEFAULT 1,
                    updated_at TEXT NOT NULL
                );
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS orders (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    order_id TEXT NOT NULL UNIQUE,
                    product_id INTEGER NOT NULL,
                    vendor_name TEXT NOT NULL,
                    product_name TEXT NOT NULL,
                    buyer_name TEXT NOT NULL,
                    quantity INTEGER NOT NULL CHECK(quantity > 0),
                    unit TEXT NOT NULL,
                    unit_price REAL NOT NULL CHECK(unit_price > 0),
                    total_amount REAL NOT NULL CHECK(total_amount > 0),
                    fulfillment_mode TEXT NOT NULL,
                    status TEXT NOT NULL,
                    demo_upi_reference TEXT NOT NULL,
                    demo_upi_uri TEXT NOT NULL,
                    idempotency_key TEXT NOT NULL UNIQUE,
                    created_at TEXT NOT NULL,
                    FOREIGN KEY(product_id) REFERENCES products(id)
                );
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS assistant_sessions (
                    session_id TEXT PRIMARY KEY,
                    product_id INTEGER NOT NULL,
                    agreed_unit_price REAL NOT NULL,
                    pending_quantity INTEGER,
                    updated_at TEXT NOT NULL
                );
                """
            )

    def _seed_default_product(self) -> None:
        with self._connect(immediate=True) as conn:
            count = conn.execute("SELECT COUNT(*) FROM products;").fetchone()[0]
            if count == 0:
                conn.execute(
                    """
                    INSERT INTO products (
                        vendor_name, product_name, quantity, unit,
                        listed_price, min_price, availability, delivery_info,
                        promo_message, dead_hour_active, dead_hour_discount_pct,
                        original_transcript, is_active, updated_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?);
                    """,
                    (
                        DEFAULT_VENDOR_NAME,
                        "Ghee Murukku",
                        30,
                        "box",
                        150.0,
                        130.0,
                        "Ready Now",
                        DEFAULT_DELIVERY_INFO,
                        "Freshly prepared today — speak or chat to order!",
                        0,
                        0,
                        "Innaiku 30 box ghee murukku ready, 150 rupees, minimum 130.",
                        1,
                        utc_now_iso(),
                    ),
                )

    @staticmethod
    def _row_to_product(row: sqlite3.Row) -> ProductState:
        dead_active = bool(row["dead_hour_active"])
        discount_pct = int(row["dead_hour_discount_pct"])
        listed = float(row["listed_price"])
        minimum = float(row["min_price"])
        effective = compute_effective_price(listed, minimum, discount_pct, dead_active)
        return ProductState(
            id=int(row["id"]),
            vendor_name=str(row["vendor_name"]),
            product_name=str(row["product_name"]),
            quantity=int(row["quantity"]),
            unit=str(row["unit"]),
            listed_price=listed,
            effective_price=effective,
            min_price=minimum,
            availability=str(row["availability"]),
            delivery_info=str(row["delivery_info"]),
            promo_message=str(row["promo_message"]),
            dead_hour_active=dead_active,
            dead_hour_discount_pct=discount_pct,
            original_transcript=str(row["original_transcript"]),
            updated_at=str(row["updated_at"]),
        )

    def get_active_product(self, product_id: Optional[int] = None) -> ProductState:
        with self._connect() as conn:
            if product_id is not None:
                row = conn.execute("SELECT * FROM products WHERE id = ?;", (product_id,)).fetchone()
            else:
                row = conn.execute(
                    "SELECT * FROM products WHERE is_active = 1 ORDER BY id DESC LIMIT 1;"
                ).fetchone()
                if row is None:
                    row = conn.execute("SELECT * FROM products ORDER BY id DESC LIMIT 1;").fetchone()
            if row is None:
                raise NotFoundError("No active storefront product found.")
            return self._row_to_product(row)

    def list_products(self) -> list[ProductState]:
        with self._connect() as conn:
            rows = conn.execute("SELECT * FROM products ORDER BY is_active DESC, updated_at DESC, id DESC;").fetchall()
            return [self._row_to_product(r) for r in rows]

    def upsert_confirmed_inventory(self, payload: InventoryConfirmRequest) -> ProductState:
        now = utc_now_iso()
        availability = payload.availability
        if payload.quantity == 0:
            availability = "Out of Stock"
        elif payload.quantity <= 5 and availability == "Ready Now":
            availability = "Limited Stock"

        promo = (
            payload.promo_message.strip()
            if payload.promo_message
            else f"Fresh {payload.product_name} ready now at ₹{int(payload.listed_price) if payload.listed_price.is_integer() else payload.listed_price}!"
        )
        delivery = payload.delivery_info.strip() or DEFAULT_DELIVERY_INFO

        with self._connect(immediate=True) as conn:
            # Deactivate previous active products so the newly confirmed item leads the storefront
            conn.execute("UPDATE products SET is_active = 0;")
            existing = conn.execute(
                "SELECT id FROM products WHERE LOWER(product_name) = LOWER(?) LIMIT 1;",
                (payload.product_name,),
            ).fetchone()

            if existing is not None:
                prod_id = int(existing["id"])
                conn.execute(
                    """
                    UPDATE products
                    SET vendor_name = ?,
                        product_name = ?,
                        quantity = ?,
                        unit = ?,
                        listed_price = ?,
                        min_price = ?,
                        availability = ?,
                        delivery_info = ?,
                        promo_message = ?,
                        dead_hour_active = 0,
                        dead_hour_discount_pct = 0,
                        original_transcript = ?,
                        is_active = 1,
                        updated_at = ?
                    WHERE id = ?;
                    """,
                    (
                        payload.vendor_name,
                        payload.product_name,
                        payload.quantity,
                        payload.unit,
                        float(payload.listed_price),
                        float(payload.min_price),
                        availability,
                        delivery,
                        promo,
                        payload.original_transcript,
                        now,
                        prod_id,
                    ),
                )
            else:
                cur = conn.execute(
                    """
                    INSERT INTO products (
                        vendor_name, product_name, quantity, unit,
                        listed_price, min_price, availability, delivery_info,
                        promo_message, dead_hour_active, dead_hour_discount_pct,
                        original_transcript, is_active, updated_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 0, 0, ?, 1, ?);
                    """,
                    (
                        payload.vendor_name,
                        payload.product_name,
                        payload.quantity,
                        payload.unit,
                        float(payload.listed_price),
                        float(payload.min_price),
                        availability,
                        delivery,
                        promo,
                        payload.original_transcript,
                        now,
                    ),
                )
                prod_id = int(cur.lastrowid)

            # Reset conversational assistant prices to match updated item
            conn.execute(
                """
                UPDATE assistant_sessions
                SET product_id = ?, agreed_unit_price = ?, pending_quantity = NULL, updated_at = ?;
                """,
                (prod_id, float(payload.listed_price), now),
            )
            row = conn.execute("SELECT * FROM products WHERE id = ?;", (prod_id,)).fetchone()
            return self._row_to_product(row)

    def activate_product(self, product_id: int) -> ProductState:
        now = utc_now_iso()
        with self._connect(immediate=True) as conn:
            row = conn.execute("SELECT * FROM products WHERE id = ?;", (product_id,)).fetchone()
            if row is None:
                raise NotFoundError(f"Product {product_id} not found.")
            conn.execute("UPDATE products SET is_active = 0;")
            conn.execute("UPDATE products SET is_active = 1, updated_at = ? WHERE id = ?;", (now, product_id))
            updated = conn.execute("SELECT * FROM products WHERE id = ?;", (product_id,)).fetchone()
            product = self._row_to_product(updated)
            conn.execute(
                "UPDATE assistant_sessions SET product_id = ?, agreed_unit_price = ?, pending_quantity = NULL, updated_at = ?;",
                (product.id, product.effective_price, now),
            )
            return product

    def apply_dead_hour_discount(self, product_id: Optional[int], discount_pct: int) -> ProductState:
        now = utc_now_iso()
        with self._connect(immediate=True) as conn:
            if product_id is not None:
                row = conn.execute("SELECT * FROM products WHERE id = ?;", (product_id,)).fetchone()
            else:
                row = conn.execute("SELECT * FROM products WHERE is_active = 1 ORDER BY id DESC LIMIT 1;").fetchone()
            if row is None:
                raise NotFoundError("No active product to apply Dead-Hour Rescue.")

            prod_id = int(row["id"])
            listed = float(row["listed_price"])
            min_p = float(row["min_price"])
            effective = compute_effective_price(listed, min_p, discount_pct, True)
            promo_msg = f"Dead-Hour Flash Offer: Now ₹{int(effective) if effective.is_integer() else effective} (was ₹{int(listed) if listed.is_integer() else listed})!"
            conn.execute(
                """
                UPDATE products
                SET dead_hour_active = 1,
                    dead_hour_discount_pct = ?,
                    promo_message = ?,
                    updated_at = ?
                WHERE id = ?;
                """,
                (discount_pct, promo_msg, now, prod_id),
            )
            updated = conn.execute("SELECT * FROM products WHERE id = ?;", (prod_id,)).fetchone()
            conn.execute(
                "UPDATE assistant_sessions SET agreed_unit_price = ?, updated_at = ? WHERE product_id = ?;",
                (effective, now, prod_id),
            )
            return self._row_to_product(updated)

    def clear_dead_hour_discount(self, product_id: Optional[int] = None) -> ProductState:
        now = utc_now_iso()
        with self._connect(immediate=True) as conn:
            if product_id is not None:
                row = conn.execute("SELECT * FROM products WHERE id = ?;", (product_id,)).fetchone()
            else:
                row = conn.execute("SELECT * FROM products WHERE is_active = 1 ORDER BY id DESC LIMIT 1;").fetchone()
            if row is None:
                raise NotFoundError("No active product found.")
            prod_id = int(row["id"])
            listed = float(row["listed_price"])
            conn.execute(
                """
                UPDATE products
                SET dead_hour_active = 0,
                    dead_hour_discount_pct = 0,
                    promo_message = ?,
                    updated_at = ?
                WHERE id = ?;
                """,
                (f"Fresh {row['product_name']} ready now at ₹{int(listed) if listed.is_integer() else listed}!", now, prod_id),
            )
            updated = conn.execute("SELECT * FROM products WHERE id = ?;", (prod_id,)).fetchone()
            conn.execute(
                "UPDATE assistant_sessions SET agreed_unit_price = ?, updated_at = ? WHERE product_id = ?;",
                (listed, now, prod_id),
            )
            return self._row_to_product(updated)

    def get_or_create_session(self, session_id: str, product: ProductState) -> tuple[float, Optional[int]]:
        now = utc_now_iso()
        with self._connect(immediate=True) as conn:
            row = conn.execute(
                "SELECT * FROM assistant_sessions WHERE session_id = ?;", (session_id,)
            ).fetchone()
            if row is None or int(row["product_id"]) != product.id:
                conn.execute(
                    """
                    INSERT INTO assistant_sessions (session_id, product_id, agreed_unit_price, pending_quantity, updated_at)
                    VALUES (?, ?, ?, NULL, ?)
                    ON CONFLICT(session_id) DO UPDATE SET
                        product_id = excluded.product_id,
                        agreed_unit_price = excluded.agreed_unit_price,
                        pending_quantity = NULL,
                        updated_at = excluded.updated_at;
                    """,
                    (session_id, product.id, product.effective_price, now),
                )
                return product.effective_price, None
            return float(row["agreed_unit_price"]), (int(row["pending_quantity"]) if row["pending_quantity"] is not None else None)

    def update_session_state(
        self,
        session_id: str,
        product_id: int,
        agreed_unit_price: float,
        pending_quantity: Optional[int],
    ) -> None:
        now = utc_now_iso()
        with self._connect(immediate=True) as conn:
            conn.execute(
                """
                INSERT INTO assistant_sessions (session_id, product_id, agreed_unit_price, pending_quantity, updated_at)
                VALUES (?, ?, ?, ?, ?)
                ON CONFLICT(session_id) DO UPDATE SET
                    product_id = excluded.product_id,
                    agreed_unit_price = excluded.agreed_unit_price,
                    pending_quantity = excluded.pending_quantity,
                    updated_at = excluded.updated_at;
                """,
                (session_id, product_id, agreed_unit_price, pending_quantity, now),
            )

    def create_order_atomic(
        self,
        request: OrderCreateRequest,
        qr_builder,
    ) -> tuple[OrderRecord, bool]:
        """Atomically validate stock, price floor, and idempotency, then persist order."""
        now = utc_now_iso()
        with self._connect(immediate=True) as conn:
            # 1. Idempotency check
            existing = conn.execute(
                "SELECT * FROM orders WHERE idempotency_key = ?;",
                (request.idempotency_key,),
            ).fetchone()
            if existing is not None:
                return self._row_to_order(existing, qr_builder), True

            # 2. Fetch target product inside write lock
            if request.product_id is not None:
                prod_row = conn.execute("SELECT * FROM products WHERE id = ?;", (request.product_id,)).fetchone()
            else:
                prod_row = conn.execute("SELECT * FROM products WHERE is_active = 1 ORDER BY id DESC LIMIT 1;").fetchone()
            if prod_row is None:
                raise NotFoundError("Product not found for ordering.")

            product = self._row_to_product(prod_row)
            unit_price = float(request.unit_price) if request.unit_price is not None else product.effective_price

            # 3. Validate bargaining floor
            if unit_price < product.min_price:
                raise PriceBelowMinimumError(
                    f"Requested price ₹{unit_price:g} is below vendor's minimum price ₹{product.min_price:g}."
                )

            # 4. Validate available stock
            if product.quantity < request.quantity:
                raise InsufficientStockError(
                    f"Only {product.quantity} {product.unit} available, cannot fulfill {request.quantity}."
                )

            new_qty = product.quantity - request.quantity
            new_availability = product.availability
            if new_qty == 0:
                new_availability = "Out of Stock"
            elif new_qty <= 5:
                new_availability = "Limited Stock"

            conn.execute(
                "UPDATE products SET quantity = ?, availability = ?, updated_at = ? WHERE id = ?;",
                (new_qty, new_availability, now, product.id),
            )

            # Generate unique sequential order ID
            next_num = conn.execute("SELECT COALESCE(MAX(id), 0) + 1 FROM orders;").fetchone()[0]
            order_id = f"KC-{datetime.now(timezone.utc).year}-{int(next_num):04d}"
            total_amount = round(unit_price * request.quantity, 2)
            demo_ref = f"DEMO-UPI-{order_id}"
            demo_upi_uri = (
                f"upi://pay?pa=demo.vendor@kuralconnect&pn={product.vendor_name.replace(' ', '%20')}"
                f"&tr={demo_ref}&am={total_amount:.2f}&cu=INR&tn=DEMO%20ORDER%20{order_id}"
            )

            conn.execute(
                """
                INSERT INTO orders (
                    order_id, product_id, vendor_name, product_name, buyer_name,
                    quantity, unit, unit_price, total_amount, fulfillment_mode,
                    status, demo_upi_reference, demo_upi_uri, idempotency_key, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?);
                """,
                (
                    order_id,
                    product.id,
                    product.vendor_name,
                    product.product_name,
                    request.buyer_name,
                    request.quantity,
                    product.unit,
                    unit_price,
                    total_amount,
                    request.fulfillment_mode,
                    "Confirmed (Demo Payment Pending)",
                    demo_ref,
                    demo_upi_uri,
                    request.idempotency_key,
                    now,
                ),
            )
            inserted = conn.execute("SELECT * FROM orders WHERE order_id = ?;", (order_id,)).fetchone()
            return self._row_to_order(inserted, qr_builder), False

    def list_orders(self, limit: int = 50) -> list[OrderRecord]:
        return self.list_orders_with_qr(lambda _: "", limit=limit)

    def list_orders_with_qr(self, qr_builder, limit: int = 50) -> list[OrderRecord]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM orders ORDER BY id DESC LIMIT ?;", (limit,)
            ).fetchall()
            return [self._row_to_order(r, qr_builder) for r in rows]

    @staticmethod
    def _row_to_order(row: sqlite3.Row, qr_builder) -> OrderRecord:
        upi_uri = str(row["demo_upi_uri"])
        return OrderRecord(
            order_id=str(row["order_id"]),
            product_id=int(row["product_id"]),
            vendor_name=str(row["vendor_name"]),
            product_name=str(row["product_name"]),
            buyer_name=str(row["buyer_name"]),
            quantity=int(row["quantity"]),
            unit=str(row["unit"]),
            unit_price=float(row["unit_price"]),
            total_amount=float(row["total_amount"]),
            fulfillment_mode=str(row["fulfillment_mode"]),
            status=str(row["status"]),
            demo_upi_reference=str(row["demo_upi_reference"]),
            demo_upi_uri=upi_uri,
            demo_qr_svg_data_uri=qr_builder(upi_uri),
            is_demo_payment=True,
            idempotency_key=str(row["idempotency_key"]),
            created_at=str(row["created_at"]),
        )
