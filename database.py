"""
Database management module for the business management system.
Handles all database operations using SQLite.
"""
import sqlite3
import os
from datetime import datetime
from typing import Optional, List, Dict, Tuple


class Database:
    def __init__(self, db_path: str = "business_data.db"):
        """Initialize database connection and create tables if they don't exist."""
        self.db_path = db_path
        self.conn = None
        self.connect()
        self.create_tables()
    
    def connect(self):
        """Establish database connection."""
        self.conn = sqlite3.connect(self.db_path, check_same_thread=False)
        self.conn.row_factory = sqlite3.Row
    
    def create_tables(self):
        """Create all necessary tables if they don't exist."""
        cursor = self.conn.cursor()
        
        # Users table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                license_key TEXT UNIQUE,
                subscription_plan TEXT DEFAULT 'basic',
                subscription_expiry DATE,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                is_active INTEGER DEFAULT 1
            )
        """)
        
        # Products table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                description TEXT,
                quantity INTEGER DEFAULT 0,
                unit_price REAL DEFAULT 0.0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Invoices table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS invoices (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                invoice_number TEXT UNIQUE NOT NULL,
                customer_name TEXT,
                customer_email TEXT,
                total_amount REAL NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                user_id INTEGER,
                FOREIGN KEY (user_id) REFERENCES users (id)
            )
        """)
        
        # Invoice items table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS invoice_items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                invoice_id INTEGER NOT NULL,
                product_id INTEGER NOT NULL,
                quantity INTEGER NOT NULL,
                unit_price REAL NOT NULL,
                subtotal REAL NOT NULL,
                FOREIGN KEY (invoice_id) REFERENCES invoices (id),
                FOREIGN KEY (product_id) REFERENCES products (id)
            )
        """)
        
        # Sales records table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS sales (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                invoice_id INTEGER NOT NULL,
                product_id INTEGER NOT NULL,
                quantity INTEGER NOT NULL,
                unit_price REAL NOT NULL,
                total_amount REAL NOT NULL,
                sale_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (invoice_id) REFERENCES invoices (id),
                FOREIGN KEY (product_id) REFERENCES products (id)
            )
        """)
        
        self.conn.commit()
    
    def execute_query(self, query: str, params: tuple = ()) -> List[sqlite3.Row]:
        """Execute a SELECT query and return results."""
        cursor = self.conn.cursor()
        cursor.execute(query, params)
        return cursor.fetchall()
    
    def execute_update(self, query: str, params: tuple = ()) -> int:
        """Execute an INSERT, UPDATE, or DELETE query."""
        cursor = self.conn.cursor()
        cursor.execute(query, params)
        self.conn.commit()
        return cursor.lastrowid
    
    # User operations
    def add_user(self, username: str, password_hash: str, license_key: str, 
                 subscription_plan: str = 'basic', expiry_date: Optional[str] = None) -> int:
        """Add a new user to the database."""
        return self.execute_update(
            """INSERT INTO users (username, password_hash, license_key, subscription_plan, subscription_expiry)
               VALUES (?, ?, ?, ?, ?)""",
            (username, password_hash, license_key, subscription_plan, expiry_date)
        )
    
    def get_user_by_username(self, username: str) -> Optional[sqlite3.Row]:
        """Get user by username."""
        results = self.execute_query("SELECT * FROM users WHERE username = ?", (username,))
        return results[0] if results else None
    
    def get_user_by_license(self, license_key: str) -> Optional[sqlite3.Row]:
        """Get user by license key."""
        results = self.execute_query("SELECT * FROM users WHERE license_key = ?", (license_key,))
        return results[0] if results else None
    
    def update_user_subscription(self, user_id: int, plan: str, expiry_date: str):
        """Update user subscription information."""
        self.execute_update(
            "UPDATE users SET subscription_plan = ?, subscription_expiry = ? WHERE id = ?",
            (plan, expiry_date, user_id)
        )
    
    # Product operations
    def add_product(self, name: str, description: str, quantity: int, unit_price: float) -> int:
        """Add a new product to inventory."""
        return self.execute_update(
            """INSERT INTO products (name, description, quantity, unit_price)
               VALUES (?, ?, ?, ?)""",
            (name, description, quantity, unit_price)
        )
    
    def get_all_products(self) -> List[sqlite3.Row]:
        """Get all products from inventory."""
        return self.execute_query("SELECT * FROM products ORDER BY name")
    
    def get_product_by_id(self, product_id: int) -> Optional[sqlite3.Row]:
        """Get product by ID."""
        results = self.execute_query("SELECT * FROM products WHERE id = ?", (product_id,))
        return results[0] if results else None
    
    def update_product(self, product_id: int, name: str, description: str, 
                      quantity: int, unit_price: float):
        """Update product information."""
        self.execute_update(
            """UPDATE products SET name = ?, description = ?, quantity = ?, 
               unit_price = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?""",
            (name, description, quantity, unit_price, product_id)
        )
    
    def delete_product(self, product_id: int):
        """Delete a product from inventory."""
        self.execute_update("DELETE FROM products WHERE id = ?", (product_id,))
    
    # Invoice operations
    def create_invoice(self, invoice_number: str, customer_name: str, 
                      customer_email: str, total_amount: float, user_id: int) -> int:
        """Create a new invoice."""
        return self.execute_update(
            """INSERT INTO invoices (invoice_number, customer_name, customer_email, total_amount, user_id)
               VALUES (?, ?, ?, ?, ?)""",
            (invoice_number, customer_name, customer_email, total_amount, user_id)
        )
    
    def add_invoice_item(self, invoice_id: int, product_id: int, 
                        quantity: int, unit_price: float, subtotal: float):
        """Add an item to an invoice."""
        self.execute_update(
            """INSERT INTO invoice_items (invoice_id, product_id, quantity, unit_price, subtotal)
               VALUES (?, ?, ?, ?, ?)""",
            (invoice_id, product_id, quantity, unit_price, subtotal)
        )
    
    def get_invoice_by_id(self, invoice_id: int) -> Optional[sqlite3.Row]:
        """Get invoice by ID."""
        results = self.execute_query("SELECT * FROM invoices WHERE id = ?", (invoice_id,))
        return results[0] if results else None
    
    def get_invoice_items(self, invoice_id: int) -> List[sqlite3.Row]:
        """Get all items for an invoice."""
        return self.execute_query(
            """SELECT ii.*, p.name as product_name 
               FROM invoice_items ii 
               JOIN products p ON ii.product_id = p.id 
               WHERE ii.invoice_id = ?""",
            (invoice_id,)
        )
    
    def get_all_invoices(self) -> List[sqlite3.Row]:
        """Get all invoices."""
        return self.execute_query("SELECT * FROM invoices ORDER BY created_at DESC")
    
    def record_sale(self, invoice_id: int, product_id: int, quantity: int, 
                   unit_price: float, total_amount: float):
        """Record a sale for reporting purposes."""
        self.execute_update(
            """INSERT INTO sales (invoice_id, product_id, quantity, unit_price, total_amount)
               VALUES (?, ?, ?, ?, ?)""",
            (invoice_id, product_id, quantity, unit_price, total_amount)
        )
    
    # Report operations
    def get_inventory_value(self) -> float:
        """Calculate total inventory value."""
        results = self.execute_query(
            "SELECT SUM(quantity * unit_price) as total FROM products"
        )
        if results and results[0]['total'] is not None:
            return float(results[0]['total'])
        return 0.0
    
    def get_sales_report(self, start_date: Optional[str] = None, 
                        end_date: Optional[str] = None) -> List[sqlite3.Row]:
        """Get sales report within date range."""
        if start_date and end_date:
            # Add time to end_date to include the entire day
            end_date_with_time = f"{end_date} 23:59:59"
            return self.execute_query(
                """SELECT * FROM sales WHERE sale_date BETWEEN ? AND ? ORDER BY sale_date DESC""",
                (start_date, end_date_with_time)
            )
        return self.execute_query("SELECT * FROM sales ORDER BY sale_date DESC")
    
    def get_profit_loss(self, start_date: Optional[str] = None, 
                       end_date: Optional[str] = None) -> Dict:
        """Calculate profit and loss."""
        if start_date and end_date:
            # Add time to end_date to include the entire day
            end_date_with_time = f"{end_date} 23:59:59"
            sales = self.execute_query(
                "SELECT SUM(total_amount) as total FROM sales WHERE sale_date BETWEEN ? AND ?",
                (start_date, end_date_with_time)
            )
        else:
            sales = self.execute_query("SELECT SUM(total_amount) as total FROM sales")
        
        if sales and sales[0]['total'] is not None:
            total_sales = float(sales[0]['total'])
        else:
            total_sales = 0.0
        
        # For simplicity, assuming cost is 70% of sales (can be customized)
        total_cost = total_sales * 0.7
        profit = total_sales - total_cost
        
        return {
            'total_sales': total_sales,
            'total_cost': total_cost,
            'profit': profit,
            'profit_margin': (profit / total_sales * 100) if total_sales > 0 else 0
        }
    
    def close(self):
        """Close database connection."""
        if self.conn:
            self.conn.close()
    
    def backup(self, backup_path: str):
        """Create a backup of the database."""
        import shutil
        shutil.copy2(self.db_path, backup_path)

