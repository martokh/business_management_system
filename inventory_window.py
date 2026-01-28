"""
Inventory management window for adding, updating, and removing products.
"""
import tkinter as tk
from tkinter import ttk, messagebox
from database import Database


class InventoryWindow:
    def __init__(self, parent, db: Database):
        """Initialize inventory management window."""
        self.parent = parent
        self.db = db
        
        self.window = tk.Toplevel(parent)
        self.window.title("Inventory Management")
        self.window.geometry("900x600")
        
        self.create_widgets()
        self.refresh_table()
    
    def create_widgets(self):
        """Create inventory management UI."""
        # Title
        title_frame = tk.Frame(self.window)
        title_frame.pack(fill="x", padx=10, pady=10)
        
        tk.Label(
            title_frame,
            text="Inventory Management",
            font=("Arial", 16, "bold")
        ).pack(side=tk.LEFT)
        
        # Add Product button
        tk.Button(
            title_frame,
            text="Add Product",
            command=self.show_add_product,
            bg="#4CAF50",
            fg="white",
            font=("Arial", 10, "bold"),
            padx=10,
            pady=5
        ).pack(side=tk.RIGHT)
        
        # Table frame
        table_frame = tk.Frame(self.window)
        table_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Scrollbars
        scrollbar_y = ttk.Scrollbar(table_frame, orient="vertical")
        scrollbar_x = ttk.Scrollbar(table_frame, orient="horizontal")
        
        # Treeview for products table
        self.tree = ttk.Treeview(
            table_frame,
            columns=("ID", "Name", "Description", "Quantity", "Unit Price", "Total Value"),
            show="headings",
            yscrollcommand=scrollbar_y.set,
            xscrollcommand=scrollbar_x.set
        )
        
        # Configure columns
        self.tree.heading("ID", text="ID")
        self.tree.heading("Name", text="Product Name")
        self.tree.heading("Description", text="Description")
        self.tree.heading("Quantity", text="Quantity")
        self.tree.heading("Unit Price", text="Unit Price")
        self.tree.heading("Total Value", text="Total Value")
        
        self.tree.column("ID", width=50)
        self.tree.column("Name", width=150)
        self.tree.column("Description", width=250)
        self.tree.column("Quantity", width=100)
        self.tree.column("Unit Price", width=120)
        self.tree.column("Total Value", width=120)
        
        scrollbar_y.config(command=self.tree.yview)
        scrollbar_x.config(command=self.tree.xview)
        
        self.tree.grid(row=0, column=0, sticky="nsew")
        scrollbar_y.grid(row=0, column=1, sticky="ns")
        scrollbar_x.grid(row=1, column=0, sticky="ew")
        
        table_frame.grid_rowconfigure(0, weight=1)
        table_frame.grid_columnconfigure(0, weight=1)
        
        # Action buttons
        action_frame = tk.Frame(self.window)
        action_frame.pack(fill="x", padx=10, pady=10)
        
        tk.Button(
            action_frame,
            text="Edit Product",
            command=self.edit_product,
            bg="#2196F3",
            fg="white",
            font=("Arial", 10),
            padx=10,
            pady=5
        ).pack(side=tk.LEFT, padx=5)
        
        tk.Button(
            action_frame,
            text="Delete Product",
            command=self.delete_product,
            bg="#f44336",
            fg="white",
            font=("Arial", 10),
            padx=10,
            pady=5
        ).pack(side=tk.LEFT, padx=5)
        
        tk.Button(
            action_frame,
            text="Refresh",
            command=self.refresh_table,
            bg="#FF9800",
            fg="white",
            font=("Arial", 10),
            padx=10,
            pady=5
        ).pack(side=tk.LEFT, padx=5)
        
        # Total inventory value
        self.total_label = tk.Label(
            action_frame,
            text="Total Inventory Value: $0.00",
            font=("Arial", 12, "bold"),
            fg="#4CAF50"
        )
        self.total_label.pack(side=tk.RIGHT, padx=10)
    
    def refresh_table(self):
        """Refresh the products table."""
        # Clear existing items
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        # Get all products
        products = self.db.get_all_products()
        total_value = 0.0
        
        for product in products:
            total_val = product['quantity'] * product['unit_price']
            total_value += total_val
            
            self.tree.insert(
                "",
                tk.END,
                values=(
                    product['id'],
                    product['name'],
                    product['description'] or "",
                    product['quantity'],
                    f"${product['unit_price']:.2f}",
                    f"${total_val:.2f}"
                )
            )
        
        # Update total value
        self.total_label.config(text=f"Total Inventory Value: ${total_value:.2f}")
    
    def show_add_product(self):
        """Show add product dialog."""
        self.show_product_dialog()
    
    def show_product_dialog(self, product_id=None):
        """Show product add/edit dialog."""
        dialog = tk.Toplevel(self.window)
        dialog.title("Add Product" if not product_id else "Edit Product")
        dialog.geometry("400x300")
        dialog.resizable(False, False)
        
        # Center dialog
        dialog.update_idletasks()
        width = dialog.winfo_width()
        height = dialog.winfo_height()
        x = (dialog.winfo_screenwidth() // 2) - (width // 2)
        y = (dialog.winfo_screenheight() // 2) - (height // 2)
        dialog.geometry(f'{width}x{height}+{x}+{y}')
        
        # Form fields
        form_frame = tk.Frame(dialog)
        form_frame.pack(pady=20, padx=20, fill="both", expand=True)
        
        # Product Name
        tk.Label(form_frame, text="Product Name:", font=("Arial", 10)).grid(
            row=0, column=0, sticky="w", pady=10
        )
        name_entry = tk.Entry(form_frame, font=("Arial", 10), width=30)
        name_entry.grid(row=0, column=1, pady=10, padx=10)
        
        # Description
        tk.Label(form_frame, text="Description:", font=("Arial", 10)).grid(
            row=1, column=0, sticky="w", pady=10
        )
        desc_entry = tk.Text(form_frame, font=("Arial", 10), width=30, height=4)
        desc_entry.grid(row=1, column=1, pady=10, padx=10)
        
        # Quantity
        tk.Label(form_frame, text="Quantity:", font=("Arial", 10)).grid(
            row=2, column=0, sticky="w", pady=10
        )
        qty_entry = tk.Entry(form_frame, font=("Arial", 10), width=30)
        qty_entry.grid(row=2, column=1, pady=10, padx=10)
        
        # Unit Price
        tk.Label(form_frame, text="Unit Price ($):", font=("Arial", 10)).grid(
            row=3, column=0, sticky="w", pady=10
        )
        price_entry = tk.Entry(form_frame, font=("Arial", 10), width=30)
        price_entry.grid(row=3, column=1, pady=10, padx=10)
        
        # Pre-fill if editing
        if product_id:
            product = self.db.get_product_by_id(product_id)
            if not product:
                messagebox.showerror("Error", "Product not found!")
                dialog.destroy()
                return
            name_entry.insert(0, product['name'])
            desc_entry.insert("1.0", product['description'] or "")
            qty_entry.insert(0, str(product['quantity']))
            price_entry.insert(0, str(product['unit_price']))
        
        def save_product():
            name = name_entry.get().strip()
            description = desc_entry.get("1.0", tk.END).strip()
            quantity = qty_entry.get().strip()
            price = price_entry.get().strip()
            
            if not name:
                messagebox.showerror("Error", "Product name is required!")
                return
            
            try:
                quantity = int(quantity) if quantity else 0
                price = float(price) if price else 0.0
                if quantity < 0:
                    messagebox.showerror("Error", "Quantity cannot be negative!")
                    return
                if price < 0:
                    messagebox.showerror("Error", "Price cannot be negative!")
                    return
            except ValueError:
                messagebox.showerror("Error", "Quantity must be an integer and price must be a number!")
                return
            
            try:
                if product_id:
                    self.db.update_product(product_id, name, description, quantity, price)
                    messagebox.showinfo("Success", "Product updated successfully!")
                else:
                    self.db.add_product(name, description, quantity, price)
                    messagebox.showinfo("Success", "Product added successfully!")
                
                dialog.destroy()
                self.refresh_table()
            except Exception as e:
                messagebox.showerror("Error", f"Failed to save product: {str(e)}")
        
        # Save button
        tk.Button(
            form_frame,
            text="Save",
            command=save_product,
            bg="#4CAF50",
            fg="white",
            font=("Arial", 10, "bold"),
            width=15,
            pady=5
        ).grid(row=4, column=0, columnspan=2, pady=20)
    
    def edit_product(self):
        """Edit selected product."""
        selection = self.tree.selection()
        if not selection:
            messagebox.showwarning("Warning", "Please select a product to edit!")
            return
        
        item = self.tree.item(selection[0])
        product_id = item['values'][0]
        self.show_product_dialog(product_id)
    
    def delete_product(self):
        """Delete selected product."""
        selection = self.tree.selection()
        if not selection:
            messagebox.showwarning("Warning", "Please select a product to delete!")
            return
        
        item = self.tree.item(selection[0])
        product_id = item['values'][0]
        product_name = item['values'][1]
        
        if messagebox.askyesno("Confirm", f"Are you sure you want to delete '{product_name}'?"):
            try:
                self.db.delete_product(product_id)
                messagebox.showinfo("Success", "Product deleted successfully!")
                self.refresh_table()
            except Exception as e:
                messagebox.showerror("Error", f"Failed to delete product: {str(e)}")

