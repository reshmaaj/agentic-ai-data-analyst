
import sqlglot
from sqlglot import exp


ALLOWED_TABLES = {
    "fact_order_items",
    "category_summary"
}

FORBIDDEN_FUNCTIONS = {
    "PG_SLEEP",
    "PG_READ_FILE",
    "PG_READ_BINARY_FILE",
    "PG_LS_DIR",
    "PG_STAT_FILE",
    "SET_CONFIG",
    "DBLINK"
}


def validate_sql(sql):

    try:
        # Parse the SQL using PostgreSQL syntax
        statements = sqlglot.parse(sql, read="postgres")

        # Allow exactly one SQL statement
        if len(statements) != 1 or statements[0] is None:
            return False, "Only one SQL statement is allowed."

        query = statements[0]

        # Only SELECT queries are allowed
        if not isinstance(query, exp.Select):
            return False, "Only SELECT queries are allowed."

        # Check all referenced tables
        for table in query.find_all(exp.Table):

            if table.db.lower() != "analytics":
                return False, "Only the analytics schema is allowed."

            if table.name.lower() not in ALLOWED_TABLES:
                return False, f"Table not allowed: {table.name}"

        # Block SELECT INTO and row-locking queries
        if query.find(exp.Into):
            return False, "SELECT INTO is not allowed."

        if query.find(exp.Lock):
            return False, "Locking queries are not allowed."

        # Block selected potentially dangerous functions
        for function in query.find_all(exp.Func):
            if function.sql_name().upper() in FORBIDDEN_FUNCTIONS:
                return False, "Potentially unsafe SQL function detected."

        return True, "SQL validation successful."

    except Exception as error:
        return False, f"Invalid SQL: {error}"


if __name__ == "__main__":

    test_query = """
    SELECT product_category, total_revenue
    FROM analytics.category_summary
    ORDER BY total_revenue DESC
    LIMIT 5;
    """

    is_valid, message = validate_sql(test_query)

    print("Valid:", is_valid)
    print("Message:", message)
