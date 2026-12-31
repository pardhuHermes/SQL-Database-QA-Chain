import streamlit as st
from database.connection import (
    create_database_engine,
    test_database_connection
)
from database.sql_generator import generate_sql
from database.schema_inspector import inspect_database_schema
from database.sql_validator import validate_sql_query
from database.query_executor import execute_sql_query
from database.answer_generator import generate_answer

from dotenv import load_dotenv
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
if "pending_sql" not in st.session_state:
    st.session_state.pending_sql = None

if "approved_sql" not in st.session_state:
    st.session_state.approved_sql = None

if "sql_status" not in st.session_state:
    st.session_state.sql_status = None

if "query_results" not in st.session_state:
    st.session_state.query_results = None

if "execution_error" not in st.session_state:
    st.session_state.execution_error = None

if "generated_answer" not in st.session_state:
    st.session_state.generated_answer = None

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
        st.toast("Please enter a database connection string.",icon='❔')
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
            st.toast(
                f"Connection string does not match "
                f"the selected database type: {database_type}.",icon='❔')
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
                st.toast(
                    f"Database connection failed: {e}"
                )

# 7. Display Configuration Status
if st.session_state.connection_status==True:
    st.toast("Database connected successfully!",icon='✅')
elif st.session_state.connection_requested is False:
    st.toast("Connect to your database to continue.",icon='❌')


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
        st.toast(
            f"Schema inspection failed: "
            f"{st.session_state.schema_error}",icon='❌')
    elif st.session_state.database_schema is not None:
        schema = st.session_state.database_schema
        tables = schema["tables"]
        relationships = schema["relationships"]
        # Database statistics
        total_tables = len(tables)
        total_columns = sum(
            len(table["columns"])
            for table in tables.values()
        )
        col1, col2, col3 = st.columns(3,divider=True)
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
            st.toast("No tables found in this database.")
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
            st.toast("No foreign key relationships found.",icon='❌')

# 8.SQL Generation Section
# SQL Generation Section

st.divider()
st.subheader("Ask Your Database")
user_question = st.text_input(
    "Enter your question",
    placeholder="Example: Show the top 5 customers by rentals"
)
if st.button("Generate SQL",type='primary'):
    # Clear previous SQL approval
    st.session_state.pending_sql = None
    st.session_state.approved_sql = None
    st.session_state.sql_status = None
    if not st.session_state.database_schema:
        st.toast("Please connect to a database first.",icon='❌')
    elif not user_question.strip():
        st.toast("Please enter a question.",icon='❔')
    else:
        try:
            with st.spinner("Generating SQL..."):
                generated_sql = generate_sql(
                    engine=st.session_state.db_engine,
                    schema_info=st.session_state.database_schema,
                    question=user_question
                )
                validated_sql = validate_sql_query(
                    sql_query=generated_sql,
                    dialect=st.session_state.db_engine.dialect.name,
                    max_rows=1000
                )
            # Store validated SQL for inspectio
            st.session_state.pending_sql = validated_sql
            st.session_state.pending_question = user_question
            st.session_state.sql_status = "pending"
            st.toast("SQL generated and validated successfully!",icon='✅')
        except ValueError as e:
            st.error(f"SQL validation failed: {e}")
        except Exception as e:
            st.error(f"SQL generation failed: {e}")

# 9.
# SQL Inspector Section

if st.session_state.pending_sql:
    st.divider()
    st.subheader("SQL Execution")
    st.caption(
        f"Your question: {st.session_state.pending_question}"
    )
    st.code(
        st.session_state.pending_sql,
        language="sql"
    )
    if st.session_state.sql_status == "pending":
        col1, col2 = st.columns(2)
        with col1:
            if st.button(
                "Execute & Answer SQL",
                type="primary",
                use_container_width=True
            ):
                # Store the exact SQL reviewed by the user
                st.session_state.approved_sql = (
                    st.session_state.pending_sql
                )
                st.session_state.sql_status = "approved"
                st.rerun()
        with col2:
            if st.button(
                "Reject SQL",
                use_container_width=True
            ):
                st.session_state.pending_sql = None
                st.session_state.approved_sql = None
                st.session_state.sql_status = "rejected"
                st.toast('SQL Query Rejected',icon='❌')
                st.rerun()
    elif st.session_state.sql_status == "approved":
        try:
            with st.spinner("Executing SQL query..."):
                dataframe = execute_sql_query(
                    engine=st.session_state.db_engine,
                    sql_query=st.session_state.approved_sql
                )
            # Store query results
            st.session_state.query_results = dataframe
            st.session_state.execution_error = None
        except Exception as e:
            st.session_state.query_results = None
            st.session_state.execution_error = str(e)
    # Display execution errors
        if st.session_state.execution_error:
            st.toast(
                f"Query execution failed: "
                f"{st.session_state.execution_error}"
            )
    # Display query results
        if st.session_state.query_results is not None:
            st.divider()
            st.subheader("Query Results")
            dataframe = st.session_state.query_results
            if dataframe.empty:
                st.toast("The query executed successfully, but no records were found.")
            else:
                st.toast("Query executed successfully!",icon='✅')
                col1, col2 = st.columns(2)
                col1.metric(
                    "Total Rows",
                    len(dataframe)
                )
                col2.metric(
                    "Total Columns",
                    len(dataframe.columns)
                )
                st.dataframe(
                    dataframe,
                    use_container_width=True,
                    hide_index=True
                )
        try: # Answer Generation Section
            with st.spinner("Analyzing database results..."):
                answer = generate_answer(
                    question=st.session_state.pending_question,
                    sql_query=st.session_state.approved_sql,
                    query_results=st.session_state.query_results,
                    dialect=st.session_state.db_engine.dialect.name
                )
            st.session_state.generated_answer = answer
        except Exception as e:
            st.error(f"Answer generation failed: {e}")
    # Display generated answer
        if st.session_state.generated_answer:
            st.markdown("### Answer")
            st.write(
                st.session_state.generated_answer
            )
        
# Answer Generation Section