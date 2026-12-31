import sqlglot
from sqlglot import exp

def validate_sql_query(sql_query, dialect, max_rows=1000):
    # 1. Check for empty SQL
    if not sql_query or not sql_query.strip():
        raise ValueError("SQL query cannot be empty.")
    # Map SQLAlchemy dialect names to SQLGlot dialect names
    dialect_mapping = {
        "sqlite": "sqlite",
        "postgresql": "postgres",
        "mysql": "mysql"
    }
    sql_dialect = dialect_mapping.get(dialect)
    if sql_dialect is None:
        raise ValueError(f"Unsupported SQL dialect: {dialect}")
    # 2. Parse SQL and check for multiple statements
    try:
        statements = [
            statement
            for statement in sqlglot.parse(
                sql_query,
                read=sql_dialect
            )
            if statement is not None
        ]
    except sqlglot.errors.ParseError as e:
        raise ValueError(f"Invalid SQL syntax: {e}")
    if len(statements) != 1:
        raise ValueError("Only one SQL statement is allowed.")
    parsed_sql = statements[0]
    # 3. Allow only SELECT-style queries
    if not isinstance(parsed_sql, exp.Query):
        raise ValueError("Only SELECT queries are allowed.")
    # Reject modification operations, including those nested in CTEs
    forbidden_operations = (
        exp.Insert,
        exp.Update,
        exp.Delete,
        exp.Create,
        exp.Drop,
        exp.Alter,
        exp.Command
    )
    for node in parsed_sql.walk():
        if isinstance(node, forbidden_operations):
            raise ValueError(
                "SQL contains a forbidden database operation."
            )
        # SELECT INTO can create or modify database objects
        if isinstance(node, exp.Into):
            raise ValueError("SELECT INTO is not allowed.")
    # 4. Enforce maximum result rows
    limit_clause = parsed_sql.args.get("limit")
    if limit_clause is not None:
        limit_expression = limit_clause.expression
        if not isinstance(limit_expression, exp.Literal):
            raise ValueError("Only a numeric LIMIT is allowed.")
        if limit_expression.is_string:
            raise ValueError("LIMIT must be a numeric value.")
        try:
            requested_limit = int(limit_expression.this)
        except (ValueError, TypeError):
            raise ValueError("Invalid LIMIT value.")
        if requested_limit < 0:
            raise ValueError("LIMIT cannot be negative.")
        if requested_limit > max_rows:
            parsed_sql.limit(max_rows, copy=False)
    else:
        parsed_sql.limit(max_rows, copy=False)
    # Return validated SQL
    return parsed_sql.sql(dialect=sql_dialect)