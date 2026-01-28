"""
Invoice generation window for creating and managing invoices.
"""
import tkinter as tk
from tkinter import ttk, messagebox
from database import Database
from datetime import datetime
import random


class InvoiceWindow:
    def __init__(self, parent, db: Database, user_id: int):
        """Initialize invoice generation window."""
        self.parent = parent
        self.db = db
        self.user_id = user_id
        self.cart_items = []  # List of (product_id, product_name, quantity, unit_price)
        self.all_products = []  # Store all products for filtering
        
        self.window = tk.Toplevel(parent)
        self.window.title("Invoice Generation")
        self.window.geometry("1000x700")
        
        self.create_widgets()
        self.load_products()
    
    def create_widgets(self):
        """Create invoice generation UI."""
        # Title
        title_frame = tk.Frame(self.window)
        title_frame.pack(fill="x", padx=10, pady=10)
        
        tk.Label(
            title_frame,
            text="Invoice Generation",
            font=("Arial", 16, "bold")
        ).pack(side=tk.LEFT)
        
        # Main container
        main_frame = tk.Frame(self.window)
        main_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Left frame - Product selection
        left_frame = tk.LabelFrame(main_frame, text="Select Products", font=("Arial", 12, "bold"))
        left_frame.pack(side=tk.LEFT, fill="both", expand=True, padx=5)
        
        # Search frame
        search_frame = tk.Frame(left_frame)
        search_frame.pack(fill="x", padx=10, pady=(10, 5))
        
        tk.Label(search_frame, text="Search Product:", font=("Arial", 10, "bold")).pack(side=tk.LEFT, padx=5)
        self.search_entry = tk.Entry(search_frame, font=("Arial", 10), width=30)
        self.search_entry.pack(side=tk.LEFT, padx=5, fill="x", expand=True)
        self.search_entry.bind('<KeyRelease>', self.filter_products)
        
        # Info label
        info_label = tk.Label(
            search_frame, 
            text="💡 Double-click product or press Enter to add (qty: 1)",
            font=("Arial", 8),
            fg="gray"
        )
        info_label.pack(side=tk.LEFT, padx=5)
        
        # Product list
        product_frame = tk.Frame(left_frame)
        product_frame.pack(fill="both", expand=True, padx=10, pady=5)
        
        scrollbar = ttk.Scrollbar(product_frame, orient="vertical")
        self.product_tree = ttk.Treeview(
            product_frame,
            columns=("ID", "Name", "Price", "Stock"),
            show="headings",
            yscrollcommand=scrollbar.set,
            height=15
        )
        
        self.product_tree.heading("ID", text="ID")
        self.product_tree.heading("Name", text="Product Name")
        self.product_tree.heading("Price", text="Price")
        self.product_tree.heading("Stock", text="Stock")
        
        self.product_tree.column("ID", width=50)
        self.product_tree.column("Name", width=200)
        self.product_tree.column("Price", width=100)
        self.product_tree.column("Stock", width=80)
        
        scrollbar.config(command=self.product_tree.yview)
        self.product_tree.pack(side=tk.LEFT, fill="both", expand=True)
        scrollbar.pack(side=tk.RIGHT, fill="y")
        
        # Bind events to add product to cart
        self.product_tree.bind('<Double-1>', lambda e: self.add_product_on_click())  # Double-click adds
        self.product_tree.bind('<Return>', lambda e: self.add_product_on_click())  # Enter key adds
        
        # Add to cart frame (optional manual add)
        add_frame = tk.Frame(left_frame)
        add_frame.pack(fill="x", padx=10, pady=5)
        
        tk.Label(add_frame, text="Manual Quantity:", font=("Arial", 9)).pack(side=tk.LEFT, padx=5)
        self.qty_entry = tk.Entry(add_frame, font=("Arial", 10), width=10)
        self.qty_entry.pack(side=tk.LEFT, padx=5)
        self.qty_entry.insert(0, "1")
        
        tk.Button(
            add_frame,
            text="Add to Cart",
            command=self.add_to_cart,
            bg="#4CAF50",
            fg="white",
            font=("Arial", 9, "bold"),
            padx=10,
            pady=3
        ).pack(side=tk.LEFT, padx=5)
        
        # Right frame - Cart and invoice details
        right_frame = tk.Frame(main_frame)
        right_frame.pack(side=tk.RIGHT, fill="both", expand=True, padx=5)
        
        # Customer details button and frame
        customer_button_frame = tk.Frame(right_frame)
        customer_button_frame.pack(fill="x", padx=10, pady=5)
        
        self.customer_details_visible = False
        self.customer_details_btn = tk.Button(
            customer_button_frame,
            text="➕ Add Customer Details (Optional)",
            command=self.toggle_customer_details,
            bg="#9E9E9E",
            fg="white",
            font=("Arial", 10, "bold"),
            padx=15,
            pady=8,
            cursor="hand2"
        )
        self.customer_details_btn.pack(fill="x")
        
        # Customer details frame (hidden by default)
        self.customer_frame = tk.LabelFrame(right_frame, text="Customer Details", font=("Arial", 12, "bold"))
        # Don't pack it initially - it will be shown when button is clicked
        
        form_frame = tk.Frame(self.customer_frame)
        form_frame.pack(padx=10, pady=10)
        
        tk.Label(form_frame, text="Customer Name:", font=("Arial", 10)).grid(
            row=0, column=0, sticky="w", pady=5
        )
        self.customer_name_entry = tk.Entry(form_frame, font=("Arial", 10), width=25)
        self.customer_name_entry.grid(row=0, column=1, pady=5, padx=5)
        
        tk.Label(form_frame, text="Customer Email:", font=("Arial", 10)).grid(
            row=1, column=0, sticky="w", pady=5
        )
        self.customer_email_entry = tk.Entry(form_frame, font=("Arial", 10), width=25)
        self.customer_email_entry.grid(row=1, column=1, pady=5, padx=5)
        
        # Cart
        self.cart_frame = tk.LabelFrame(right_frame, text="Cart", font=("Arial", 12, "bold"))
        self.cart_frame.pack(fill="both", expand=True, padx=10, pady=5)
        
        cart_table_frame = tk.Frame(self.cart_frame)
        cart_table_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        cart_scrollbar = ttk.Scrollbar(cart_table_frame, orient="vertical")
        self.cart_tree = ttk.Treeview(
            cart_table_frame,
            columns=("Product", "Quantity", "Price", "Subtotal"),
            show="headings",
            yscrollcommand=cart_scrollbar.set,
            height=10
        )
        
        self.cart_tree.heading("Product", text="Product")
        self.cart_tree.heading("Quantity", text="Qty")
        self.cart_tree.heading("Price", text="Price")
        self.cart_tree.heading("Subtotal", text="Subtotal")
        
        self.cart_tree.column("Product", width=150)
        self.cart_tree.column("Quantity", width=80)
        self.cart_tree.column("Price", width=100)
        self.cart_tree.column("Subtotal", width=100)
        
        cart_scrollbar.config(command=self.cart_tree.yview)
        self.cart_tree.pack(side=tk.LEFT, fill="both", expand=True)
        cart_scrollbar.pack(side=tk.RIGHT, fill="y")
        
        # Total and actions
        total_frame = tk.Frame(right_frame)
        total_frame.pack(fill="x", padx=10, pady=10)
        
        self.total_label = tk.Label(
            total_frame,
            text="Total: $0.00",
            font=("Arial", 14, "bold"),
            fg="#4CAF50"
        )
        self.total_label.pack(side=tk.LEFT)
        
        action_frame = tk.Frame(total_frame)
        action_frame.pack(side=tk.RIGHT)
        
        tk.Button(
            action_frame,
            text="Remove 1 Quantity",
            command=self.remove_from_cart,
            bg="#f44336",
            fg="white",
            font=("Arial", 10),
            padx=10,
            pady=5,
            cursor="hand2"
        ).pack(side=tk.LEFT, padx=5)
        
        tk.Button(
            action_frame,
            text="Clear Cart",
            command=self.clear_cart,
            bg="#FF9800",
            fg="white",
            font=("Arial", 10),
            padx=10,
            pady=5
        ).pack(side=tk.LEFT, padx=5)
        
        tk.Button(
            action_frame,
            text="Generate Invoice",
            command=self.generate_invoice,
            bg="#2196F3",
            fg="white",
            font=("Arial", 10, "bold"),
            padx=10,
            pady=5
        ).pack(side=tk.LEFT, padx=5)
    
    def load_products(self):
        """Load all products from database."""
        self.all_products = self.db.get_all_products()
        self.filter_products()
    
    def filter_products(self, event=None):
        """Filter products based on search query."""
        # Clear existing items
        for item in self.product_tree.get_children():
            self.product_tree.delete(item)
        
        # Get search query
        search_query = self.search_entry.get().strip().lower()
        
        # Filter products
        if search_query:
            filtered_products = []
            for product in self.all_products:
                # Search by name (partial match) or ID
                product_id_str = str(product['id'])
                product_name_lower = product['name'].lower()
                
                if (search_query in product_name_lower or 
                    product_id_str.startswith(search_query) or
                    search_query in product_id_str):
                    filtered_products.append(product)
        else:
            filtered_products = self.all_products
        
        # Display filtered products
        for product in filtered_products:
            stock = product['quantity']
            stock_display = f"{stock}" if stock > 0 else "Out of Stock"
            
            item = self.product_tree.insert(
                "",
                tk.END,
                values=(
                    product['id'],
                    product['name'],
                    f"${product['unit_price']:.2f}",
                    stock_display
                )
            )
            
            # Highlight out of stock items
            if stock == 0:
                self.product_tree.set(item, "Stock", "Out of Stock")
    
    
    def add_product_on_click(self):
        """Add product to cart when clicked (adds 1 quantity)."""
        selection = self.product_tree.selection()
        if not selection:
            return
        
        # Add with quantity 1
        item = self.product_tree.item(selection[0])
        product_id = item['values'][0]
        product_name = item['values'][1]
        price_str = item['values'][2].replace('$', '').strip()
        unit_price = float(price_str)
        stock_str = item['values'][3]
        
        if stock_str == "Out of Stock":
            messagebox.showwarning("Warning", "This product is out of stock!")
            return
        
        stock = int(stock_str)
        
        if stock <= 0:
            messagebox.showwarning("Warning", "This product is out of stock!")
            return
        
        # Check if product already in cart
        for i, (pid, pname, qty, price) in enumerate(self.cart_items):
            if pid == product_id:
                new_qty = qty + 1
                if new_qty > stock:
                    messagebox.showerror("Error", f"Insufficient stock! Available: {stock}")
                    return
                self.cart_items[i] = (pid, pname, new_qty, price)
                self.update_cart_display()
                return
        
        # Add new item to cart with quantity 1
        self.cart_items.append((product_id, product_name, 1, unit_price))
        self.update_cart_display()
    
    def add_to_cart(self):
        """Add selected product to cart with specified quantity."""
        selection = self.product_tree.selection()
        if not selection:
            messagebox.showwarning("Warning", "Please select a product!")
            return
        
        item = self.product_tree.item(selection[0])
        product_id = item['values'][0]
        product_name = item['values'][1]
        price_str = item['values'][2].replace('$', '').strip()
        unit_price = float(price_str)
        stock_str = item['values'][3]
        
        if stock_str == "Out of Stock":
            messagebox.showwarning("Warning", "This product is out of stock!")
            return
        
        stock = int(stock_str)
        
        try:
            qty_str = self.qty_entry.get().strip()
            quantity = int(qty_str) if qty_str else 1
            if quantity <= 0:
                messagebox.showerror("Error", "Quantity must be greater than 0!")
                return
            if quantity > stock:
                messagebox.showerror("Error", f"Insufficient stock! Available: {stock}")
                return
        except ValueError:
            messagebox.showerror("Error", "Please enter a valid quantity!")
            return
        
        # Check if product already in cart
        for i, (pid, pname, qty, price) in enumerate(self.cart_items):
            if pid == product_id:
                new_qty = qty + quantity
                if new_qty > stock:
                    messagebox.showerror("Error", f"Insufficient stock! Available: {stock}")
                    return
                self.cart_items[i] = (pid, pname, new_qty, price)
                self.update_cart_display()
                self.qty_entry.delete(0, tk.END)
                self.qty_entry.insert(0, "1")
                return
        
        # Add new item to cart
        self.cart_items.append((product_id, product_name, quantity, unit_price))
        self.update_cart_display()
        self.qty_entry.delete(0, tk.END)
        self.qty_entry.insert(0, "1")
    
    def remove_from_cart(self):
        """Remove one quantity from selected item in cart."""
        selection = self.cart_tree.selection()
        if not selection:
            messagebox.showwarning("Warning", "Please select an item to remove quantity from!")
            return
        
        index = self.cart_tree.index(selection[0])
        
        if index >= len(self.cart_items):
            return
        
        # Get current item
        product_id, product_name, quantity, unit_price = self.cart_items[index]
        
        # Decrease quantity by 1
        new_quantity = quantity - 1
        
        if new_quantity <= 0:
            # Remove item completely if quantity reaches 0
            self.cart_items.pop(index)
        else:
            # Update quantity
            self.cart_items[index] = (product_id, product_name, new_quantity, unit_price)
        
        self.update_cart_display()
    
    def clear_cart(self):
        """Clear all items from cart."""
        if self.cart_items and messagebox.askyesno("Confirm", "Clear all items from cart?"):
            self.cart_items = []
            self.update_cart_display()
    
    def update_cart_display(self):
        """Update cart display and total."""
        # Clear cart tree
        for item in self.cart_tree.get_children():
            self.cart_tree.delete(item)
        
        total = 0.0
        for product_id, product_name, quantity, unit_price in self.cart_items:
            subtotal = quantity * unit_price
            total += subtotal
            
            self.cart_tree.insert(
                "",
                tk.END,
                values=(
                    product_name,
                    quantity,
                    f"${unit_price:.2f}",
                    f"${subtotal:.2f}"
                )
            )
        
        self.total_label.config(text=f"Total: ${total:.2f}")
    
    def toggle_customer_details(self):
        """Toggle customer details section visibility."""
        if self.customer_details_visible:
            # Hide customer details
            self.customer_frame.pack_forget()
            self.customer_details_btn.config(
                text="➕ Add Customer Details (Optional)",
                bg="#9E9E9E"
            )
            self.customer_details_visible = False
            # Clear fields when hiding
            self.customer_name_entry.delete(0, tk.END)
            self.customer_email_entry.delete(0, tk.END)
        else:
            # Show customer details
            self.customer_frame.pack(fill="x", padx=10, pady=5, before=self.cart_frame)
            self.customer_details_btn.config(
                text="➖ Hide Customer Details",
                bg="#607D8B"
            )
            self.customer_details_visible = True
    
    def generate_invoice(self):
        """Generate and save invoice."""
        if not self.cart_items:
            messagebox.showwarning("Warning", "Cart is empty! Add products to generate invoice.")
            return
        
        # Customer details are optional
        customer_name = self.customer_name_entry.get().strip() if self.customer_details_visible else ""
        customer_email = self.customer_email_entry.get().strip() if self.customer_details_visible else ""
        
        # If customer details section is visible and name is entered, validate it
        if self.customer_details_visible and not customer_name:
            messagebox.showerror("Error", "Please enter customer name or hide the customer details section!")
            return
        
        # Generate invoice number
        invoice_number = f"INV-{datetime.now().strftime('%Y%m%d')}-{random.randint(1000, 9999)}"
        
        # Calculate total
        total_amount = sum(qty * price for _, _, qty, price in self.cart_items)
        
        try:
            # Create invoice
            invoice_id = self.db.create_invoice(
                invoice_number,
                customer_name,
                customer_email,
                total_amount,
                self.user_id
            )
            
            # Add invoice items and record sales
            for product_id, _, quantity, unit_price in self.cart_items:
                subtotal = quantity * unit_price
                self.db.add_invoice_item(invoice_id, product_id, quantity, unit_price, subtotal)
                self.db.record_sale(invoice_id, product_id, quantity, unit_price, subtotal)
                
                # Update product quantity
                product = self.db.get_product_by_id(product_id)
                if product:
                    new_quantity = product['quantity'] - quantity
                    if new_quantity < 0:
                        new_quantity = 0  # Prevent negative quantities
                    self.db.update_product(
                        product_id,
                        product['name'],
                        product['description'],
                        new_quantity,
                        product['unit_price']
                    )
                else:
                    messagebox.showerror("Error", f"Product with ID {product_id} not found!")
                    return
            
            messagebox.showinfo(
                "Success",
                f"Invoice generated successfully!\nInvoice Number: {invoice_number}\nTotal: ${total_amount:.2f}"
            )
            
            # Clear form
            self.cart_items = []
            self.update_cart_display()
            if self.customer_details_visible:
                self.customer_name_entry.delete(0, tk.END)
                self.customer_email_entry.delete(0, tk.END)
            self.load_products()
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to generate invoice: {str(e)}")

