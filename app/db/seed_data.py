import os
import random

import psycopg2
from faker import Faker

fake = Faker()

# Load from environment or default
DB_NAME = os.getenv("POSTGRES_DB", "app")
DB_USER = os.getenv("POSTGRES_USER", "postgres")
DB_PASSWORD = os.getenv("POSTGRES_PASSWORD", "postgres")
DB_HOST = os.getenv("POSTGRES_HOST", "localhost")
DB_PORT = os.getenv("POSTGRES_PORT", "5432")

# Schema configuration
NUM_CUSTOMERS = 100
NUM_PRODUCTS = 50
NUM_ORDERS = 1000
MAX_ORDER_ITEMS_PER_ORDER = 10
PRODUCT_CATEGORIES = [
    "Electronics",
    "Books",
    "Clothing",
    "Home",
    "Toys",
]
ORDER_STATUSES = [
    "pending",
    "shipped",
    "cancelled",
]
REGIONS = [
    "North",
    "South",
    "East",
    "West",
]


def connect():
    return psycopg2.connect(
        dbname=DB_NAME,
        user=DB_USER,
        password=DB_PASSWORD,
        host=DB_HOST,
        port=DB_PORT,
    )


def seed():
    with connect() as conn:
        conn.autocommit = True
        with conn.cursor() as cur:
            # Set the search_path to widgets schema
            cur.execute("SET search_path TO widgets;")

            # Clear existing data
            cur.execute(
                """TRUNCATE shipments, order_items, orders, products, customers RESTART
                 IDENTITY CASCADE;"""
            )

            # Insert customers
            for i in range(1, NUM_CUSTOMERS + 1):
                cur.execute(
                    """INSERT INTO customers (id, name, email, region)
                    VALUES (%s, %s, %s, %s);""",
                    (
                        i,
                        fake.name(),
                        fake.unique.email(),
                        random.choice(REGIONS),
                    ),
                )

            # Insert products
            for i in range(1, NUM_PRODUCTS + 1):
                cur.execute(
                    "INSERT INTO products (id, name, category) VALUES (%s, %s, %s);",
                    (
                        i,
                        fake.word().capitalize(),
                        random.choice(PRODUCT_CATEGORIES),
                    ),
                )

            # Insert orders
            for i in range(1, NUM_ORDERS + 1):
                cur.execute(
                    """INSERT INTO orders (id, customer_id, order_date, status)
                     VALUES (%s, %s, %s, %s);""",
                    (
                        i,
                        random.randint(1, NUM_CUSTOMERS),
                        fake.date_between(start_date="-120d", end_date="today"),
                        random.choice(ORDER_STATUSES),
                    ),
                )

            # Insert order_items
            order_item_id = 1
            for order_id in range(1, NUM_ORDERS + 1):
                for _ in range(random.randint(1, MAX_ORDER_ITEMS_PER_ORDER)):
                    cur.execute(
                        """INSERT INTO order_items (id, order_id, product_id, quantity,
                        price_per_unit) VALUES (%s, %s, %s, %s, %s);""",
                        (
                            order_item_id,
                            order_id,
                            random.randint(1, NUM_PRODUCTS),
                            random.randint(1, 5),
                            round(random.uniform(10.0, 1000.0), 2),
                        ),
                    )
                    order_item_id += 1

            # Insert shipments
            shipment_id = 1
            for order_id in range(1, NUM_ORDERS + 1):
                if random.random() < 0.6:
                    cur.execute(
                        """INSERT INTO shipments (id, order_id, shipped_date,
                        tracking_number) VALUES (%s, %s, %s, %s);""",
                        (
                            shipment_id,
                            order_id,
                            fake.date_between(start_date="-100d", end_date="today"),
                            fake.uuid4(),
                        ),
                    )
                    shipment_id += 1

    print("✅ Database seeded with sample data.")


if __name__ == "__main__":
    seed()
