# 🗄️ SQL Database Q&A Assistant

An AI-powered **SQL Database Q&A Assistant** that allows users to interact with relational databases using natural language. Instead of manually writing SQL queries, users can ask questions in plain English, and the application automatically generates SQL, validates it, executes it, and explains the results.

Built using **Python, LangChain, SQLAlchemy, OpenAI API, SQLGlot, Pandas, and Streamlit**.

## 🚀 Project Overview

The SQL Database Q&A Assistant bridges the gap between natural language and relational databases.

Users can connect their database and ask questions such as:

- What are the top 10 customers by total sales?
- Which products have the highest prices?
- What is the average salary of employees?
- Show the total number of orders for each customer.

The application understands the database structure, generates appropriate SQL queries, validates them for safety, and presents the results with an AI-generated explanation.

## ✨ Key Features

- **Database Connectivity:** Connect to relational databases using SQLAlchemy.
- **Automatic Schema Inspection:** Retrieves tables, columns, data types, primary keys, and foreign-key relationships directly from the connected database.
- **Database Intelligence Panel:** Displays the database structure and relationships.
- **Natural Language to SQL:** Converts user questions into SQL queries using LangChain and OpenAI.
- **SQL Validation:** Uses SQLGlot to parse and validate generated SQL queries.
- **SQL Inspector:** Allows users to review and approve or reject generated SQL before execution.
- **Safe Query Execution:** Revalidates approved queries and executes them through SQLAlchemy.
- **DataFrame Results:** Displays query results in a structured Pandas DataFrame.
- **AI-Powered Answer Generation:** Converts database results into understandable natural-language explanations.

## 🛠️ Tech Stack

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| Streamlit | Interactive web application |
| LangChain | LLM integration and chain development |
| OpenAI API | SQL generation and answer generation |
| SQLAlchemy | Database connectivity and SQL execution |
| SQLGlot | SQL parsing and validation |
| Pandas | Processing and displaying query results |
| SQLite / PostgreSQL | Relational database support |
| Python-dotenv | Environment variable management |

## 🏗️ Application Architecture

The application follows a multi-stage workflow:

```text
             User
               |
               v
       Streamlit Interface
               |
               v
       Database Connection
           (SQLAlchemy)
               |
               v
       Schema Introspection
               |
               v
      Database Intelligence
             Panel
               |
               v
        User's Question
               |
               v
       SQL Generation Chain
         (LangChain + LLM)
               |
               v
        SQL Validation
            (SQLGlot)
               |
               v
          SQL Inspector
               |
        +------+------+
        |             |
      Reject        Approve
        |             |
        v             v
      Stop       SQL Execution
                 (SQLAlchemy)
                      |
                      v
                Query Results
                  (Pandas)
                      |
                      v
             Answer Generation
               (LangChain)
                      |
                      v
             Natural Language
                   Answer
```

## ⚙️ How It Works

### 1. Database Connection

Users provide their database connection string through the Streamlit interface.

SQLAlchemy creates the database engine and establishes connectivity.

### 2. Automatic Schema Inspection

The application uses SQLAlchemy's Inspector to retrieve database metadata, including:

- Table names
- Column names
- Data types
- Primary keys
- Foreign keys
- Table relationships

This information is formatted and provided to the SQL generation chain as context.

### 3. SQL Generation Chain

When a user asks a question, LangChain passes the following information to the LLM:

- Database dialect
- Database schema
- User's natural-language question

The LLM generates an SQL query based on the available database structure.

### 4. SQL Validation

SQLGlot parses the generated SQL and checks whether it follows the application's permitted query rules.

The validation stage checks for:
- Valid SQL syntax
- Single-statement queries
- Read-only query types
- Forbidden database operations
- Maximum row limits

### 5. SQL Inspector

Before executing a query, the application displays the generated SQL to the user.

Users can inspect the query and choose to:

- Approve the query for execution.
- Reject the query.

This provides transparency and gives users control over the SQL execution process.

### 6. SQL Execution

Once approved, the exact validated SQL query is revalidated and executed using SQLAlchemy.

The retrieved records are converted into a Pandas DataFrame for structured presentation.

### 7. Answer Generation

A second LangChain chain receives the original question and the actual query results.

The LLM interprets the retrieved data and generates a clear, human-readable answer.

The answer is grounded in the supplied query results rather than relying on the LLM to invent database information.

## 📁 Project Structure

```text
SQL-Database-QA-Chain/
│
├── app.py
│
├── database/
│   ├── __init__.py
│   ├── connection.py
│   ├── schema_inspector.py
│   ├── sql_generator.py
│   ├── sql_validator.py
│   ├── query_executor.py
│   └── answer_generator.py
│
├── .env
├── .gitignore
└── requirements.txt
```

## 📦 Installation and Setup

### 1. Clone the Repository

```bash
git clone <your-repository-url>
cd SQL-Database-QA-Chain
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
```

Activate it:

**Windows:**
```bash
venv\Scripts\activate
```

**Linux / macOS:**
```bash
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the project root:

```env
OPENAI_API_KEY=your_openai_api_key
```

Never commit your API key or database credentials to GitHub.

### 5. Run the Application

```bash
streamlit run app.py
```

The Streamlit application will open in your browser.

## 🔐 Security Considerations

Database security is an important part of this project.

The application incorporates several safety measures:

- SQLGlot-based SQL parsing and validation.
- Restrictions on destructive SQL operations.
- Single-statement query validation.
- Maximum row limits.
- SQL review and approval before execution.
- Revalidation immediately before execution.

**Important:** SQLGlot validation and user approval are not complete security boundaries. For production environments, use database-level read-only credentials, appropriate query timeouts, resource limits, and additional restrictions on potentially unsafe SQL functions.

Database credentials should remain on the backend and should never be included in LLM prompts.

## 📚 Key Concepts Learned

Through this project, I explored and implemented several important concepts:

1. **SQLAlchemy Engine:** Creating and managing database connections.
2. **Database Introspection:** Retrieving database metadata programmatically.
3. **SQLAlchemy Inspector:** Understanding tables, columns, primary keys, and foreign keys.
4. **LangChain LCEL:** Building LLM chains using prompt templates, models, and output parsers.
5. **Natural Language to SQL:** Generating database queries from user questions.
6. **SQLGlot:** Parsing SQL statements and inspecting their structure.
7. **SQL Validation:** Restricting generated queries to permitted operations.
8. **Human-in-the-Loop:** Reviewing and approving AI-generated SQL before execution.
9. **SQL Execution:** Executing queries and retrieving results using SQLAlchemy.
10. **Pandas DataFrames:** Processing and displaying database query results.
11. **LLM-Based Answer Generation:** Converting structured database results into natural-language responses.

## 🔮 Future Improvements

- Support additional relational databases such as MySQL.
- Add query execution timeouts and advanced resource controls.
- Improve SQL validation with stricter table and function allow-lists.
- Add conversational memory for follow-up questions.
- Introduce query history and downloadable results.
- Add visualization capabilities for query results.
- Improve error handling and database connection management.
- Implement authentication and role-based access control.

## 👨‍💻 Author

**Pardhu Kakunuri**

Developed as a hands-on AI and database engineering project to explore how Large Language Models can interact with relational databases through natural language.

**Technologies:** Python | LangChain | SQLAlchemy | OpenAI | SQLGlot | Pandas | Streamlit

---

⭐ If you find this project interesting, consider giving the repository a star!
