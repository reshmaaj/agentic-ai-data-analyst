
import plotly.express as px
import pandas as pd


def create_chart(results, question):

    if results.empty:
        print("No data available to create a chart.")
        return None

    # Identify categorical and numeric columns
    categorical_columns = results.select_dtypes(
        include=["object", "category"]
    ).columns.tolist()

    numeric_columns = results.select_dtypes(
        include=["number"]
    ).columns.tolist()

    if not categorical_columns or not numeric_columns:
        print("Suitable columns for a chart were not found.")
        return None

    category_col = categorical_columns[0]
    numeric_col = numeric_columns[0]

    print(f"\nCreating bar chart: {category_col} vs {numeric_col}")

    fig = px.bar(
        results,
        x=category_col,
        y=numeric_col,
        title=question,
        text_auto=".2s",
        labels={
            category_col: category_col.replace("_", " ").title(),
            numeric_col: numeric_col.replace("_", " ").title()
        }
    )

    fig.update_layout(
        xaxis_title=category_col.replace("_", " ").title(),
        yaxis_title=numeric_col.replace("_", " ").title(),
        template="plotly_white"
    )

    return fig


if __name__ == "__main__":

    # Sample data for testing
    sample_results = pd.DataFrame({
        "customer_state": ["SP", "RJ", "MG", "RS", "PR"],
        "total_product_revenue": [
            5202955.05,
            1824092.67,
            1585308.03,
            750304.02,
            683083.76
        ]
    })

    chart = create_chart(
        sample_results,
        "Top 5 States by Product Revenue"
    )

    if chart:
        chart.show()
