
import os

from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL

load_dotenv()

# PostgreSQL connection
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
    print("Starting geolocation transformation...")

    with engine.begin() as connection:

        # Create staging table with exact duplicates removed
        connection.execute(text("""
            CREATE TABLE staging.geolocation AS
            SELECT DISTINCT *
            FROM raw.geolocation;
        """))

        # Verify row counts
        raw_count = connection.execute(text("""
            SELECT COUNT(*) FROM raw.geolocation;
        """)).scalar()

        staging_count = connection.execute(text("""
            SELECT COUNT(*) FROM staging.geolocation;
        """)).scalar()

    print(f"Raw rows: {raw_count:,}")
    print(f"Staging rows: {staging_count:,}")
    print(f"Duplicates removed: {raw_count - staging_count:,}")

    print("Geolocation transformation completed!")

except Exception as error:
    print("Transformation failed!")
    print(error)
    raise

finally:
    engine.dispose()
