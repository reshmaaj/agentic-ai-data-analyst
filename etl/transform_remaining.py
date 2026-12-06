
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

transformations = {
    "order_reviews": """
        CREATE TABLE staging.order_reviews AS
        SELECT
            review_id,
            order_id,
            review_score,
            review_comment_title,
            review_comment_message,
            review_creation_date,
            review_answer_timestamp
        FROM raw.order_reviews;
    """,

    "products": """
        CREATE TABLE staging.products AS
        SELECT
            product_id,
            product_category_name,
            product_name_lenght,
            product_description_lenght,
            product_photos_qty,
            product_weight_g,
            product_length_cm,
            product_height_cm,
            product_width_cm
        FROM raw.products;
    """,

    "sellers": """
        CREATE TABLE staging.sellers AS
        SELECT
            seller_id,
            seller_zip_code_prefix,
            TRIM(seller_city) AS seller_city,
            UPPER(TRIM(seller_state)) AS seller_state
        FROM raw.sellers;
    """,

    "category_translation": """
        CREATE TABLE staging.category_translation AS
        SELECT
            TRIM(product_category_name) AS product_category_name,
            TRIM(product_category_name_english) AS product_category_name_english
        FROM raw.category_translation;
    """
}

try:
    print("Starting remaining transformations...")

    with engine.begin() as connection:
        for table_name, query in transformations.items():

            connection.execute(text(
                f"DROP TABLE IF EXISTS staging.{table_name};"
            ))

            connection.execute(text(query))

            count = connection.execute(text(
                f"SELECT COUNT(*) FROM staging.{table_name};"
            )).scalar()

            print(f"staging.{table_name}: {count:,} rows")

    print("\nAll remaining transformations completed!")

except Exception as error:
    print("Transformation failed!")
    print(error)
    raise

finally:
    engine.dispose()
