
import os
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL

load_dotenv()

database_url = URL.create(
    drivername="postgresql+psycopg2",
    username=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
    host=os.getenv("DB_HOST"),
    port=int(os.getenv("DB_PORT")),
    database=os.getenv("DB_NAME"),
)

engine = create_engine(database_url)

try:
    print("Building analytics.fact_order_items...")

    with engine.begin() as connection:

        connection.execute(text("""
            DROP TABLE IF EXISTS analytics.fact_order_items;
        """))

        connection.execute(text("""
            CREATE TABLE analytics.fact_order_items AS
            SELECT
                oi.order_id,
                oi.order_item_id,
                oi.product_id,
                oi.seller_id,

                o.customer_id,
                o.order_status,
                o.order_purchase_timestamp,
                o.order_approved_at,
                o.order_delivered_carrier_date,
                o.order_delivered_customer_date,
                o.order_estimated_delivery_date,

                c.customer_unique_id,
                c.customer_city,
                c.customer_state,

                p.product_category_name,
                ct.product_category_name_english,

                s.seller_city,
                s.seller_state,

                oi.shipping_limit_date,
                oi.price,
                oi.freight_value,

                (oi.price + oi.freight_value)
                    AS item_total,

                EXTRACT(YEAR FROM o.order_purchase_timestamp)
                    AS order_year,

                EXTRACT(MONTH FROM o.order_purchase_timestamp)
                    AS order_month

            FROM staging.order_items oi

            LEFT JOIN staging.orders o
                ON oi.order_id = o.order_id

            LEFT JOIN staging.customers c
                ON o.customer_id = c.customer_id

            LEFT JOIN staging.products p
                ON oi.product_id = p.product_id

            LEFT JOIN staging.category_translation ct
                ON p.product_category_name =
                   ct.product_category_name

            LEFT JOIN staging.sellers s
                ON oi.seller_id = s.seller_id;
        """))

        total_rows = connection.execute(text("""
            SELECT COUNT(*)
            FROM analytics.fact_order_items;
        """)).scalar()

        total_revenue = connection.execute(text("""
            SELECT ROUND(SUM(price)::numeric, 2)
            FROM analytics.fact_order_items;
        """)).scalar()

    print(f"Fact table rows: {total_rows:,}")
    print(f"Product revenue: {total_revenue}")
    print("Fact table created successfully!")

except Exception as error:
    print("Fact table creation failed!")
    print(error)
    raise

finally:
    engine.dispose()
