import pandas as pd
from sqlalchemy import text
from sqlalchemy.engine import Engine
from database.sql_validator import validate_sql_query


def execute_sql_query(
    engine: Engine,
    sql_query: str
) -> pd.DataFrame:
    # Validate the approved SQL again
    validated_sql = validate_sql_query(
        sql_query=sql_query,
        dialect=engine.dialect.name,
        max_rows=1000
    )
    # Execute the validated SQL
    with engine.connect() as connection:
        result = connection.execute(
            text(validated_sql)
        )
        # Retrieve column names
        columns = result.keys()
        # Retrieve query results
        rows = result.fetchall()
        # Convert results into DataFrame
        dataframe = pd.DataFrame(
            rows,
            columns=columns
        )
    return dataframe
