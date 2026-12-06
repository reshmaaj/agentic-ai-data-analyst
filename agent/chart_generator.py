
import plotly.express as px
from plotly.io import show


def generate_chart(results, question, show=True):

    if results.empty:
        print("No data available to visualize.")
        return None

    # Identify numeric columns
    numeric_columns = results.select_dtypes(
        include="number"
    ).columns.tolist()

    if len(results.columns) < 2 or not numeric_columns:
        print("Not enough data to generate a chart.")
        return None

    x_column = results.columns[0]
    y_column = numeric_columns[0]

    # Choose chart type
    if len(results) <= 10:
        fig = px.bar(
            results,
            x=x_column,
            y=y_column,
            title=question,
            text_auto=".2s"
        )
    else:
        fig = px.line(
            results,
            x=x_column,
            y=y_column,
            title=question,
            markers=True
        )


    fig.update_layout(
        template="plotly_white",
        title={
            "text": question,
            "x": 0.02,
            "xanchor": "left"
        },
        xaxis_title=x_column.replace("_", " ").title(),
        yaxis_title=y_column.replace("_", " ").title(),
        font=dict(
            family="Arial",
            size=13
        ),
        margin=dict(
            l=40,
            r=30,
            t=70,
            b=50
        )
    )

    # Format monetary values
    if any(word in y_column.lower() for word in [
        "revenue", "price", "freight", "item_total"
    ]):
        fig.update_yaxes(tickprefix="R$ ", tickformat=",.0f")

    if show:
        fig.show()

    return fig
    

   
