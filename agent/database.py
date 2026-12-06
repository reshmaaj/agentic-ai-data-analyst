
import os
import pandas as pd

from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL

from agent.sql_validator import validate_sql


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


def execute_sql(sql):

    # Step 1: Validate SQL
    is_valid, message = validate_sql(sql)

    if not is_valid:
        raise ValueError(f"SQL rejected: {message}")

    print("SQL validation successful.")

    # Step 2: Execute inside a read-only transaction
    with engine.connect() as connection:

        with connection.begin():

            connection.exec_driver_sql(
                "SET TRANSACTION READ ONLY"
            )

            connection.exec_driver_sql(
                "SET LOCAL statement_timeout = '15000'"
            )

            result = pd.read_sql_query(
                text(sql),
                connection
            )

    print("Query executed successfully.")

    return result


if __name__ == "__main__":

    test_query = """
    SELECT
        product_category,
        total_revenue
    FROM analytics.category_summary
    ORDER BY total_revenue DESC
    LIMIT 5;
    """

    results = execute_sql(test_query)

    print("\nTop 5 product categories:")
    print(results.to_string(index=False))

    engine.dispose()
