
from sqlalchemy import inspect


def inspect_database_schema(engine):

    # Create SQLAlchemy Inspector
    inspector = inspect(engine)

    schema_info = {
        "tables": {},
        "relationships": []
    }

    # Retrieve all table names
    table_names = inspector.get_table_names()

    for table_name in table_names:

        # Retrieve column information
        columns = inspector.get_columns(table_name)

        # Retrieve primary key information
        primary_key = inspector.get_pk_constraint(table_name)

        primary_key_columns = (
            primary_key.get("constrained_columns") or []
        )

        # Retrieve foreign key information
        foreign_keys = inspector.get_foreign_keys(table_name)

        column_details = []

        for column in columns:

            column_name = column["name"]

            column_details.append({
                "name": column_name,
                "type": str(column["type"]),
                "nullable": column["nullable"],
                "primary_key": column_name in primary_key_columns
            })

        # Store table information
        schema_info["tables"][table_name] = {
            "columns": column_details,
            "primary_keys": primary_key_columns,
            "foreign_keys": foreign_keys
        }

        # Store table relationships
        for foreign_key in foreign_keys:

            schema_info["relationships"].append({
                "from_table": table_name,
                "from_columns": foreign_key["constrained_columns"],
                "to_table": foreign_key["referred_table"],
                "to_columns": foreign_key["referred_columns"]
            })

    return schema_info
