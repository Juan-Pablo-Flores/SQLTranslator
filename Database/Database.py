import sqlite3
from File import read_file
from StructuredOutput import ResponseValidation

class Database:
    def __init__(self) -> None:
        self.database = self.create_database()

    @property
    def schema_sql(self) -> str:
        return read_file('Database/schema.sql')

    @property
    def data_sql(self) -> str:
        return read_file('Database/data.sql')

    def create_database(self) -> sqlite3.Connection:
        with sqlite3.connect(':memory:') as conn:
            conn.executescript(self.schema_sql)
        return conn

    def execute_query(self, query: str) -> sqlite3.Cursor:
        with self.database as conn:
            return conn.execute(query)
    
    def test_query(self, query: str) -> ResponseValidation:
        try:
            self.execute_query(query)
            return ResponseValidation(
                is_valid_query=True,
                error=""
            )
        except Exception as e:
            return ResponseValidation(
                is_valid_query=False,
                error=str(e)
            )

