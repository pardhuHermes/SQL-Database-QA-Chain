from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

def format_schema(schema_info):

    schema_text = ""

    for table_name, table_info in schema_info["tables"].items():

        schema_text += f"\nTable: {table_name}\n"

        schema_text += "Columns:\n"

        for column in table_info["columns"]:

            schema_text += (
                f"- {column['name']} "
                f"({column['type']})"
            )

            if column["primary_key"]:
                schema_text += " PRIMARY KEY"

            schema_text += "\n"

        schema_text += "\n"

    schema_text += "\nRelationships:\n"

    for relationship in schema_info["relationships"]:

        schema_text += (
            f"- {relationship['from_table']}."
            f"{', '.join(relationship['from_columns'])}"
            f" references "
            f"{relationship['to_table']}."
            f"{', '.join(relationship['to_columns'])}\n"
        )

    return schema_text


def create_sql_generation_chain():

    llm = ChatOpenAI(
        model="gpt-6-luna",
        temperature=1
    )

    prompt = ChatPromptTemplate.from_messages([

        (
            "system",
            """
            You are an expert SQL developer.

            Your task is to generate SQL queries based on
            the user's question and the provided database schema.

            Follow these rules:

            1. Generate SQL compatible with the given database dialect.
            2. Use only tables and columns present in the schema.
            3. Use correct JOIN conditions based on relationships.
            4. Generate only SELECT queries.
            5. Do not generate INSERT, UPDATE, DELETE, DROP,
               ALTER, CREATE, or other modification statements.
            6. Do not assume columns or relationships that are
               not provided in the schema.
            7. If the question cannot be answered using the
               available schema, explain why.
            8. Return only the SQL query without Markdown
               formatting or additional explanations.
            Database Dialect:
            {dialect}
            Database Schema:
            {schema}
            """
        ),

        (
            "human",
            "Generate an SQL query for this question:\n{question}"
        )

    ])

    sql_chain = prompt | llm | StrOutputParser()

    return sql_chain

def generate_sql(engine, schema_info, question):

    # Format the database schema
    schema_text = format_schema(schema_info)

    # Get database dialect automatically
    dialect = engine.dialect.name

    # Create SQL generation chain
    sql_chain = create_sql_generation_chain()

    # Generate SQL
    generated_sql = sql_chain.invoke({

        "dialect": dialect,
        "schema": schema_text,
        "question": question

    })

    return generated_sql