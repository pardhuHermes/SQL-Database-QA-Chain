import streamlit as st
from database.connection import (
    create_database_engine,
    test_database_connection
)
from database.sql_generator import generate_sql
from database.schema_inspector import inspect_database_schema
from dotenv import load_dotenv
## sqlite:///C:/Users/Pardhu/Agentic AI/SQL-Database-QA-Chain/sakila.db
load_dotenv()

## 1.Page configuration
st.set_page_config(
    page_title="Dynamic SQL Assistant",
    layout="wide",
    page_icon="🗄️"
    )

## 2.Session State Initialization
if "database_config" not in st.session_state:
    st.session_state.database_config = None

if "connection_requested" not in st.session_state:
    st.session_state.connection_requested = False

## 3.Database Session State Initialization
if "db_engine" not in st.session_state:
    st.session_state.db_engine = None

if "connection_status" not in st.session_state:
    st.session_state.connection_status = False
## Schema Inpector Session State Initialization
if "database_schema" not in st.session_state:
    st.session_state.database_schema = None

if "schema_error" not in st.session_state:
    st.session_state.schema_error = None

## 4.Title 
st.title("🗄️ Dynamic SQL Assistant")
st.write("Connect your Database & interact with Natural English Language")
st.divider()

## 5.SQL Form
st.subheader("Database Configuration")
with st.form(key="Database Connection"):
    database_type  = st.selectbox('Select Database',options=["SQLite","PostgreSQL"],placeholder="Database Type...")
    connection_string = st.text_input('Connection String',type='password')
    st.caption("Note:  Your connection string is given to Backend not to LLM/AI")
    st.caption('Connection string-> "sqlite:" or "postgresql://" or "postgresql+psycopg://"')
    connect_button = st.form_submit_button(label='Connect Database',use_container_width=True,type='primary')

## 6.Handle Form Submission
if connect_button:
    # Clear previous connection state
    if st.session_state.db_engine is not None:
        st.session_state.db_engine.dispose()

    st.session_state.db_engine = None
    st.session_state.connection_status = False
    st.session_state.connection_requested = False
    st.session_state.database_config = None
    st.session_state.database_schema = None
    st.session_state.schema_error = None

    if not connection_string.strip():
        st.error("Please enter a database connection string.")
    else:
        if database_type == "SQLite":
            valid_prefix = connection_string.startswith("sqlite:")
            if valid_prefix==True:
                connection_string = connection_string.replace(
                    "sqlite:///",
                    "sqlite:///file:",1)
                connection_string += "?mode=ro&uri=true"
        else:
            valid_prefix = connection_string.startswith(("postgresql://", "postgresql+psycopg://"))
        if not valid_prefix:
            st.error(
                f"Connection string does not match "
                f"the selected database type: {database_type}.")
        else:
            try:
                # Create SQLAlchemy Engine
                engine = create_database_engine(connection_string)
                # Test actual database connectivity
                test_database_connection(engine)
                # Save successful connection
                st.session_state.db_engine = engine
                st.session_state.database_config = {
                    "database_type": database_type
                }
                st.session_state.connection_status = True
                st.session_state.connection_requested = True
            except Exception as e:
                st.error(
                    f"Database connection failed: {e}"
                )

# 7. Display Configuration Status
if st.session_state.connection_status:
    st.divider()
    st.subheader("Database Connection Status")
    st.success("Database connected successfully!")
    st.metric(
        "Connected Database",
        st.session_state.database_config["database_type"]
        )
elif st.session_state.connection_requested is False:
    st.info("Connect your database to continue.")


# -----------------------------------
# 7. Database Intelligence Panel
# -----------------------------------

if st.session_state.connection_status:
    st.divider()
    st.subheader("Database Intelligence Panel")
    # Inspect database only once per connection
    if st.session_state.database_schema is None:
        try:
            st.session_state.database_schema = (
                inspect_database_schema(
                    st.session_state.db_engine
                )
            )
        except Exception as e:
            st.session_state.schema_error = str(e)
    if st.session_state.schema_error:
        st.error(
            f"Schema inspection failed: "
            f"{st.session_state.schema_error}"
        )
    elif st.session_state.database_schema is not None:
        schema = st.session_state.database_schema
        tables = schema["tables"]
        relationships = schema["relationships"]
        st.success("Database schema retrieved successfully!")
        # Database statistics
        total_tables = len(tables)
        total_columns = sum(
            len(table["columns"])
            for table in tables.values()
        )
        col1, col2, col3 = st.columns(3)
        col1.metric("Total Tables", total_tables)
        col2.metric("Total Columns", total_columns)
        col3.metric(
            "Relationships",
            len(relationships)
        )
        st.divider()
        # Display individual table information
        st.markdown("### Tables and Columns")
        if not tables:
            st.info("No tables found in this database.")
        with st.expander('All Tables'):
            for table_name, table_info in tables.items():
                with st.expander(f"📋 {table_name}"):
                    st.dataframe(
                        table_info["columns"],
                        use_container_width=True,
                        hide_index=True
                    )
                    st.write(
                        "**Primary Keys:**",
                        table_info["primary_keys"] or "None"
                    )
                    st.write(
                        "**Foreign Keys:**",
                        table_info["foreign_keys"] or "None"
                    )
        # Display relationships
        st.markdown("### Table Relationships")
        if relationships:
            relationship_text = "\n".join(
                [
            f"{relationship['from_table']}."
            f"{', '.join(relationship['from_columns'])}"
            f"  →  "
            f"{relationship['to_table']}."
            f"{', '.join(relationship['to_columns'])}"
            for relationship in relationships
                ]
            )   
            st.text_area(
                label="Table Relationships",
                value=relationship_text,
                height=250,
                disabled=True
                )
        else:
            st.info("No foreign key relationships found.")

# 8.SQL Generation Section
st.divider()
st.subheader("Ask Your Database")
user_question = st.text_input(
    "Enter your question",
    placeholder="Example: Show the top 5 customers by ...."
)
# what are the top cities i which highest paying actors live in
if st.button("Generate SQL",type='primary'):
        try:
            with st.spinner("Generating SQL..."):
                generated_sql = generate_sql(
                    engine=st.session_state.db_engine,
                    schema_info=st.session_state.database_schema,
                    question=user_question
                )
            st.subheader("Generated SQL")
            st.code(generated_sql, language="sql")
        except Exception as e:
            st.error(f"SQL generation failed: {e}")


