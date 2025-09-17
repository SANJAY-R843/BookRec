"""
Mock database implementation for development purposes.
This allows the app to function without an actual MySQL connection.
"""
from collections import defaultdict
import time
import random
from typing import Dict, List, Any, Optional
from datetime import datetime

class MockDB:
    def __init__(self):
        # Initialize in-memory database
        self.tables = {
            'Users': [],
            'Books': [],
            'Genres': [],
            'BookGenres': [],
            'ReadingHistory': [],
            'Ratings': [],
            'Recommendations': []
        }
        
        # Auto-increment IDs
        self.id_counters = defaultdict(lambda: 1)
        
        # Create some sample data
        self._create_sample_data()
    
    def _create_sample_data(self):
        # Add sample genres
        genre_names = ['Fantasy', 'Mystery', 'Romance', 'Science Fiction', 'Thriller', 
                      'Historical', 'Biography', 'Self-help', 'Horror', 'Adventure']
        for genre_name in genre_names:
            self.tables['Genres'].append({
                'id': self.id_counters['Genres'],
                'genre_name': genre_name
            })
            self.id_counters['Genres'] += 1
        
        # Add sample books
        sample_books = [
            {
                'title': 'The Great Adventure',
                'author': 'John Smith',
                'description': 'An epic journey through uncharted lands.',
                'cover_url': 'https://example.com/covers/adventure.jpg',
                'published_year': 2020
            },
            {
                'title': 'Mystery at Midnight',
                'author': 'Jane Doe',
                'description': 'A thrilling mystery that will keep you guessing.',
                'cover_url': 'https://example.com/covers/mystery.jpg',
                'published_year': 2019
            },
            {
                'title': 'Love in Paris',
                'author': 'Emily Roberts',
                'description': 'A romantic tale set in the city of lights.',
                'cover_url': 'https://example.com/covers/romance.jpg',
                'published_year': 2021
            }
        ]
        
        for book in sample_books:
            book_id = self.id_counters['Books']
            book['id'] = book_id
            self.tables['Books'].append(book)
            self.id_counters['Books'] += 1
            
            # Assign random genres to books
            genre_ids = random.sample(range(1, len(genre_names) + 1), 2)
            for genre_id in genre_ids:
                self.tables['BookGenres'].append({
                    'id': self.id_counters['BookGenres'],
                    'book_id': book_id,
                    'genre_id': genre_id
                })
                self.id_counters['BookGenres'] += 1

    def insert(self, table: str, data: Dict[str, Any]) -> int:
        """Insert data into a table and return the ID"""
        if table not in self.tables:
            raise ValueError(f"Table {table} does not exist")
        
        # Add ID if not provided
        if 'id' not in data:
            data['id'] = self.id_counters[table]
            self.id_counters[table] += 1
            
        # Add timestamps for certain tables
        if table == 'Users' and 'created_at' not in data:
            data['created_at'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        elif table == 'ReadingHistory' and 'read_at' not in data:
            data['read_at'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        elif table == 'Ratings' and 'rated_at' not in data:
            data['rated_at'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        elif table == 'Recommendations' and 'recommended_at' not in data:
            data['recommended_at'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        self.tables[table].append(data)
        return data['id']
    
    def select(self, table: str, conditions: Dict[str, Any] = None) -> List[Dict[str, Any]]:
        """Select data from a table with optional conditions"""
        if table not in self.tables:
            raise ValueError(f"Table {table} does not exist")
        
        if not conditions:
            return self.tables[table]
        
        # Filter results based on conditions
        results = []
        for row in self.tables[table]:
            match = True
            for key, value in conditions.items():
                if key not in row or row[key] != value:
                    match = False
                    break
            
            if match:
                results.append(row)
        
        return results
    
    def select_one(self, table: str, conditions: Dict[str, Any] = None) -> Optional[Dict[str, Any]]:
        """Select a single row from a table with optional conditions"""
        results = self.select(table, conditions)
        if results:
            return results[0]
        return None
    
    def join(self, table1: str, table2: str, join_column: str, conditions: Dict[str, Any] = None) -> List[Dict[str, Any]]:
        """Perform a join operation between two tables"""
        if table1 not in self.tables or table2 not in self.tables:
            raise ValueError(f"Table {table1} or {table2} does not exist")
        
        results = []
        for row1 in self.tables[table1]:
            for row2 in self.tables[table2]:
                if row1[join_column] == row2[join_column]:
                    # Check conditions if specified
                    if conditions:
                        match = True
                        for key, value in conditions.items():
                            # Determine which table the key belongs to
                            if key in row1 and row1[key] != value:
                                match = False
                                break
                            elif key in row2 and row2[key] != value:
                                match = False
                                break
                        
                        if not match:
                            continue
                    
                    # Merge rows
                    merged_row = {**row1, **row2}
                    results.append(merged_row)
        
        return results
    
    def update(self, table: str, data: Dict[str, Any], conditions: Dict[str, Any]) -> int:
        """Update rows in a table and return the number of affected rows"""
        if table not in self.tables:
            raise ValueError(f"Table {table} does not exist")
        
        count = 0
        for row in self.tables[table]:
            match = True
            for key, value in conditions.items():
                if key not in row or row[key] != value:
                    match = False
                    break
            
            if match:
                for key, value in data.items():
                    row[key] = value
                count += 1
        
        return count
    
    def delete(self, table: str, conditions: Dict[str, Any]) -> int:
        """Delete rows from a table and return the number of affected rows"""
        if table not in self.tables:
            raise ValueError(f"Table {table} does not exist")
        
        original_count = len(self.tables[table])
        new_rows = []
        
        for row in self.tables[table]:
            match = True
            for key, value in conditions.items():
                if key not in row or row[key] != value:
                    match = False
                    break
            
            if not match:
                new_rows.append(row)
        
        self.tables[table] = new_rows
        return original_count - len(new_rows)

# Singleton instance
mock_db = MockDB()