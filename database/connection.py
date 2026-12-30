from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine

def create_database_engine(connection_string):
    """
    Create an SQLAlchemy engine using the supplied
    database connection string.
    """
    engine = create_engine(
        connection_string,
        pool_pre_ping=True,
        connect_args={"timeout":10}
        )
    return engine

def test_database_connection(engine):
    """test whether the database connection is working"""
    with engine.connect() as connection:
        connection.execute(text("Select 1"))
    return True

