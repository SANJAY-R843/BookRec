import mysql.connector
from app.config import DB_HOST, DB_USER, DB_PASSWORD, DB_NAME
import os

# Mock database flag
USE_MOCK_DB = True  # Set to False if you want to use a real MySQL database

if USE_MOCK_DB:
    from app.mock_db import mock_db
    
    class MockConnection:
        """Mock MySQL connection that uses our in-memory database"""
        def __init__(self, mock_db_instance):
            self.mock_db = mock_db_instance
            self.is_connected = True
        
        def cursor(self, dictionary=False):
            """Return a mock cursor"""
            return MockCursor(self.mock_db, dictionary)
        
        def commit(self):
            """Mock commit operation"""
            pass
        
        def close(self):
            """Mock close operation"""
            self.is_connected = False
    
    class MockCursor:
        """Mock MySQL cursor that interacts with our in-memory database"""
        def __init__(self, mock_db_instance, dictionary=False):
            self.mock_db = mock_db_instance
            self.dictionary = dictionary
            self.lastrowid = None
            self._results = []
            self._result_index = 0
        
        def execute(self, query, params=None):
            """Execute a query against the mock database"""
            query = query.lower().strip()
            
            # INSERT query
            if query.startswith("insert into"):
                table_name = query.split("insert into ")[1].split(" ")[0].strip()
                if params and isinstance(params, tuple):
                    # Extract column names from query
                    columns_start = query.find("(")
                    columns_end = query.find(")")
                    if columns_start != -1 and columns_end != -1:
                        columns = query[columns_start+1:columns_end].split(",")
                        columns = [col.strip() for col in columns]
                        
                        # Create data dictionary
                        data = {}
                        for i, col in enumerate(columns):
                            if i < len(params):
                                data[col] = params[i]
                        
                        # Insert data
                        self.lastrowid = self.mock_db.insert(table_name, data)
                else:
                    print(f"Warning: No parameters provided for INSERT query: {query}")
            
            # SELECT query
            elif query.startswith("select"):
                # Handle basic SELECT queries
                if "from" in query:
                    table_name = query.split("from")[1].strip().split(" ")[0].strip()
                    
                    # Handle WHERE conditions
                    conditions = {}
                    if "where" in query:
                        where_clause = query.split("where")[1].strip()
                        if params and isinstance(params, tuple):
                            # Simple handling for parameterized WHERE clause
                            if "=" in where_clause and "?" not in where_clause:
                                field, _ = where_clause.split("=", 1)
                                field = field.strip()
                                if len(params) == 1:
                                    conditions[field] = params[0]
                            elif "%s" in where_clause:
                                # Try to extract field name before =
                                field_parts = where_clause.split("=")
                                if len(field_parts) > 0:
                                    field = field_parts[0].strip()
                                    if len(params) == 1:
                                        conditions[field] = params[0]
                    
                    # Execute the select
                    self._results = self.mock_db.select(table_name, conditions)
                    self._result_index = 0
                    
            # Other queries (not fully implemented)
            else:
                print(f"Warning: Unsupported query type: {query}")
                self._results = []
                self._result_index = 0
                
            return self
        
        def fetchone(self):
            """Fetch one result"""
            if self._result_index < len(self._results):
                result = self._results[self._result_index]
                self._result_index += 1
                return result
            return None
        
        def fetchall(self):
            """Fetch all results"""
            results = self._results[self._result_index:]
            self._result_index = len(self._results)
            return results
        
        def close(self):
            """Close the cursor"""
            pass

def get_connection():
    """Get a database connection (real or mock)"""
    if USE_MOCK_DB:
        return MockConnection(mock_db)
    else:
        try:
            return mysql.connector.connect(
                host=DB_HOST,
                user=DB_USER,
                password=DB_PASSWORD,
                database=DB_NAME
            )
        except Exception as e:
            print(f"Error connecting to MySQL: {e}")
            print("Falling back to mock database")
            return MockConnection(mock_db)
