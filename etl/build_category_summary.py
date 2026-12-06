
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
    print("Building category summary...")

    with engine.begin() as connection:

        connection.execute(text("""
            DROP TABLE IF EXISTS analytics.category_summary;
        """))

        connection.execute(text("""
            CREATE TABLE analytics.category_summary AS
            SELECT
                COALESCE(
                    product_category_name_english,
                    'Uncategorized'
                ) AS product_category,

                COUNT(*) AS total_items,
                COUNT(DISTINCT order_id) AS total_orders,

                ROUND(SUM(price)::numeric, 2)
                    AS total_revenue,

                ROUND(AVG(price)::numeric, 2)
                    AS average_item_price,

                ROUND(SUM(freight_value)::numeric, 2)
                    AS total_freight

            FROM analytics.fact_order_items

            GROUP BY 1;
        """))

        count = connection.execute(text("""
            SELECT COUNT(*)
            FROM analytics.category_summary;
        """)).scalar()

    print(f"Category groups created: {count}")
    print("Category summary completed!")

except Exception as error:
    print("Category summary failed!")
    print(error)
    raise

finally:
    engine.dispose()
