import streamlit as st
from database.connection import (
    create_database_engine,
    test_database_connection
)

## Page configuration
st.set_page_config(
    page_title="Dynamic SQL Assistant",
    layout="wide",
    page_icon="🗄️"
    )

## Session State Initialization
if "database_config" not in st.session_state:
    st.session_state.database_config = None

if "connection_requested" not in st.session_state:
    st.session_state.connection_requested = False

## Database Session State Initialization
if "db_engine" not in st.session_state:
    st.session_state.db_engine = None

if "connection_status" not in st.session_state:
    st.session_state.connection_status = False

## Title 
st.title("🗄️ Dynamic SQL Assistant")
st.write("Connect your Database & interact with Natural English Language")
st.divider()

## SQL Form
st.subheader("Database Configuration")
with st.form(key="Database Connection"):
    database_type  = st.selectbox('Select Database',options=["SQLite","PostgreSQL"],placeholder="Database Type...")
    connection_string = st.text_input('Connection String',type='password')
    st.caption("Note:  Your connection string is given to Backend not to LLM/AI")
    st.caption('Connection string-> "sqlite:" or "postgresql://" or "postgresql+psycopg://"')
    connect_button = st.form_submit_button(label='Connect Database',use_container_width=True,type='primary')

## Handle Form Submission
if connect_button:
    # Clear previous connection state
    if st.session_state.db_engine is not None:
        st.session_state.db_engine.dispose()

    st.session_state.db_engine = None
    st.session_state.connection_status = False
    st.session_state.connection_requested = False
    st.session_state.database_config = None

    if not connection_string.strip():
        st.error("Please enter a database connection string.")
    else:
        if database_type == "SQLite":
            valid_prefix = connection_string.startswith("sqlite:")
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
# -----------------------------------
# 6. Display Configuration Status
# -----------------------------------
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

