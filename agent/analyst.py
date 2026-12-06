from agent.chart_generator import generate_chart
from agent.llm_client import generate_sql, generate_insight
from agent.database import execute_sql



def ask_analyst(question):

    print("\nGenerating SQL...")
    sql_query = generate_sql(question)

    print("\nGenerated SQL:")
    print(sql_query)

    print("\nExecuting validated query...")
    results = execute_sql(sql_query)

    print("\nAnalysis results:")
    print(results.to_string(index=False))

    print("\nGenerating business insights...")
    insight = generate_insight(
        question,
        sql_query,
        results
    )

    print("\nBusiness Insights:")
    print(insight)

    print("\nGenerating visualization...")
    generate_chart(results, question)

    return results, insight



if __name__ == "__main__":

    question = input("\nAsk your data analyst a question: ")

    ask_analyst(question)
