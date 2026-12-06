import sys
from pathlib import Path

# Add project root to Python path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

import streamlit as st

from agent.graph import analyst_graph
from agent.chart_generator import generate_chart

# import streamlit as st

# from agent.graph import analyst_graph
# from agent.chart_generator import generate_chart


# --------------------------------------------------
# 1. PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Agentic AI Data Analyst",
    page_icon="📊",
    layout="wide"
)


# --------------------------------------------------
# 2. CUSTOM STYLING
# --------------------------------------------------

st.markdown("""
<style>
div.stButton > button[kind="primary"] {
    min-height: 2.5rem;
    font-size: 0.95rem;
    font-weight: 600;
    border-radius: 8px;
    padding: 0.35rem 1.5rem;
    width: auto;
}

div.stButton > button[kind="secondary"] {
    min-height: 2.1rem;
    font-size: 0.78rem;
    border-radius: 7px;
    padding: 0.25rem 0.5rem;
    white-space: nowrap;
}
</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# 3. SESSION STATE
# --------------------------------------------------

if "query_history" not in st.session_state:
    st.session_state.query_history = []


def select_question(question):
    st.session_state.question_input = question


def build_conversation_context():

    history = st.session_state.query_history

    if not history:
        return ""

    item = history[-1]

    return f"""
Previous business question:
{item['question']}

Previous SQL:
{item['sql']}

Previous business insight:
{item['insight']}
"""


# --------------------------------------------------
# 4. KPI DISPLAY FUNCTION
# --------------------------------------------------

def display_kpis(results):

    numeric_columns = [
        col for col in results.select_dtypes(include="number").columns
        if not any(word in col.lower() for word in [
            "id", "year", "month", "zip", "zipcode"
        ])
    ]

    st.subheader("Key Metrics")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Records Returned",
        f"{len(results):,}"
    )

    if numeric_columns:

        metric_column = numeric_columns[0]

        total = results[metric_column].sum()
        average = results[metric_column].mean()

        is_currency = any(
            word in metric_column.lower()
            for word in ["revenue", "price", "freight", "item_total"]
        )

        if is_currency:
            total_value = f"R$ {total:,.2f}"
            average_value = f"R$ {average:,.2f}"
        else:
            total_value = f"{total:,.2f}"
            average_value = f"{average:,.2f}"

        col2.metric(
            f"Total {metric_column.replace('_', ' ').title()}",
            total_value
        )

        col3.metric(
            f"Average {metric_column.replace('_', ' ').title()}",
            average_value
        )


# --------------------------------------------------
# 5. APPLICATION HEADER
# --------------------------------------------------

st.title("Agentic AI Data Analyst")

st.write(
    "Ask business questions in natural language "
    "and get SQL results, AI insights, and visualizations."
)


# --------------------------------------------------
# 6. QUESTION INPUT
# --------------------------------------------------

st.markdown("### Ask your data analyst a question")

question = st.text_input(
    "Enter your business question:",
    key="question_input",
    placeholder="e.g. Which five product categories generated the highest revenue?",
    label_visibility="collapsed"
)


# --------------------------------------------------
# 7. ASK ANALYST BUTTON
# --------------------------------------------------

ask_clicked = st.button(
    "✦  Ask Analyst",
    key="ask_analyst",
    type="primary",
    use_container_width=True
)


# --------------------------------------------------
# 8. SUGGESTED QUESTIONS
# --------------------------------------------------

st.caption("Click a suggestion to fill the question box.")

sample_questions = [
    (
        "Top categories",
        "Which five product categories generated the highest revenue?"
    ),
    (
        "Top states",
        "Which five customer states generated the highest product revenue?"
    ),
    (
        "Monthly trend",
        "What is the monthly revenue trend?"
    ),
    (
        "Order status",
        "Which order statuses are most common?"
    ),
    (
        "Avg. order value",
        "What is the average order value?"
    )
]

columns = st.columns(5)

for column, (label, full_question) in zip(columns, sample_questions):

    with column:
        st.button(
            label,
            key=f"sample_{label}",
            help=full_question,
            use_container_width=True,
            on_click=select_question,
            args=(full_question,)
        )


# --------------------------------------------------
# 9. ANALYST EXECUTION - LANGGRAPH
# --------------------------------------------------

if ask_clicked:

    if not question.strip():

        st.warning("Please enter a question.")

    else:

        try:

            conversation_context = build_conversation_context()

            # Run the complete LangGraph workflow
            with st.spinner("Your AI analyst is working..."):

                result = analyst_graph.invoke({
                    "question": question,
                    "conversation_context": conversation_context,
                    "sql_query": None,
                    "results": None,
                    "insight": None,
                    "status": "",
                    "error": None
                })

            status = result["status"]

            # Unsupported question
            if status == "unsupported":

                st.warning(
                    "This question cannot be answered using the available data."
                )

                st.write(result.get("error") or "Please try another question.")

            # Clarification required
            elif status == "clarify":

                st.info("I need a little clarification.")

                st.write(result.get("error") or "Please clarify your question.")

            # SQL validation failed
            elif status == "invalid":

                st.error("The generated SQL did not pass validation.")

                st.write(result.get("error"))

            # SQL execution failed
            elif status == "execution_error":

                st.error("The query could not be executed.")

                st.write(result.get("error"))

            # Successful workflow
            elif status == "valid":

                sql_query = result["sql_query"]
                results = result["results"]
                insight = result["insight"]

                st.divider()

                st.subheader("Generated SQL")
                st.code(sql_query, language="sql")

                # Empty result handling
                if results.empty:

                    st.info("No records found for your question.")

                else:

                    # Display KPIs
                    display_kpis(results)

                    # Display results
                    st.subheader("Query Results")

                    currency_columns = [
                        col for col in results.columns
                        if any(word in col.lower() for word in [
                            "revenue",
                            "price",
                            "freight",
                            "item_total"
                        ])
                    ]

                    format_dict = {
                        col: "R$ {:,.2f}"
                        for col in currency_columns
                    }

                    st.dataframe(
                        results.style.format(format_dict),
                        use_container_width=True
                    )

                    # Display business insights
                    st.subheader("Business Insights")
                    st.write(insight)

                    # Generate chart
                    st.subheader("Data Visualization")

                    with st.spinner("Creating your chart..."):

                        fig = generate_chart(
                            results,
                            question,
                            show=False
                        )

                    if fig is not None:

                        st.plotly_chart(
                            fig,
                            use_container_width=True
                        )

                    # Save successful analysis
                    st.session_state.query_history.append({
                        "question": question,
                        "sql": sql_query,
                        "results": results.copy(),
                        "insight": insight
                    })

        except Exception:

            st.error(
                "We couldn't complete your analysis. "
                "Please check your question or try again."
            )

            with st.expander("Technical error details"):

                import traceback

                st.code(traceback.format_exc())


# --------------------------------------------------
# 10. QUERY HISTORY
# --------------------------------------------------

st.divider()

st.subheader("Query History")

if st.session_state.query_history:

    if st.button("Clear History"):

        st.session_state.query_history = []

        st.rerun()


if st.session_state.query_history:

    for index, item in enumerate(
        reversed(st.session_state.query_history),
        start=1
    ):

        with st.expander(
            f"Question {index}: {item['question']}"
        ):

            st.markdown("**Generated SQL**")

            st.code(
                item["sql"],
                language="sql"
            )

            st.markdown("**Query Results**")

            st.dataframe(
                item["results"],
                use_container_width=True
            )

            st.markdown("**Business Insights**")

            st.markdown(item["insight"])

else:

    st.info("Your previous questions will appear here.")
