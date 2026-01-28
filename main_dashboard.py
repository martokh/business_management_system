"""
Main dashboard window for the business management system.
"""
import tkinter as tk
from tkinter import messagebox
from database import Database
from inventory_window import InventoryWindow
from invoice_window import InvoiceWindow
from reports_window import ReportsWindow
from subscription_window import SubscriptionWindow
import os
from datetime import datetime


class MainDashboard:
    def __init__(self, root, user):
        """Initialize main dashboard."""
        self.root = root
        self.user = user
        self.db = Database()
        
        # Set up main window
        self.root.title("Business Management System - Dashboard")
        self.root.geometry("1000x700")
        try:
            if os.name == 'nt':
                self.root.state('zoomed')
        except:
            pass  # Fallback if state not supported
        
        self.create_widgets()
        self.setup_backup_schedule()
    
    def create_widgets(self):
        """Create dashboard UI."""
        # Header
        header_frame = tk.Frame(self.root, bg="#2196F3", height=80)
        header_frame.pack(fill="x")
        header_frame.pack_propagate(False)
        
        title_label = tk.Label(
            header_frame,
            text="Business Management System",
            font=("Arial", 20, "bold"),
            bg="#2196F3",
            fg="white"
        )
        title_label.pack(side=tk.LEFT, padx=20, pady=20)
        
        user_label = tk.Label(
            header_frame,
            text=f"Welcome, {self.user['username']} | Plan: {self.user['subscription_plan'].upper()}",
            font=("Arial", 12),
            bg="#2196F3",
            fg="white"
        )
        user_label.pack(side=tk.RIGHT, padx=20, pady=20)
        
        # Main content area
        content_frame = tk.Frame(self.root)
        content_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Dashboard cards
        cards_frame = tk.Frame(content_frame)
        cards_frame.pack(fill="x", pady=20)
        
        # Inventory card
        inventory_card = self.create_card(
            cards_frame,
            "Inventory Management",
            "Manage your product inventory\nAdd, edit, and remove products",
            "#4CAF50",
            self.open_inventory
        )
        inventory_card.pack(side=tk.LEFT, padx=10, fill="both", expand=True)
        
        # Invoice card
        invoice_card = self.create_card(
            cards_frame,
            "Invoice Generation",
            "Create and manage invoices\nGenerate invoices from inventory",
            "#2196F3",
            self.open_invoice
        )
        invoice_card.pack(side=tk.LEFT, padx=10, fill="both", expand=True)
        
        # Reports card
        reports_card = self.create_card(
            cards_frame,
            "Reports & Analytics",
            "View business reports\nExport to PDF or Excel",
            "#FF9800",
            self.open_reports
        )
        reports_card.pack(side=tk.LEFT, padx=10, fill="both", expand=True)
        
        # Subscription card
        subscription_card = self.create_card(
            cards_frame,
            "Subscription",
            "Manage subscription and license\nUpgrade your plan",
            "#9C27B0",
            self.open_subscription
        )
        subscription_card.pack(side=tk.LEFT, padx=10, fill="both", expand=True)
        
        # Quick stats frame
        self.stats_frame = tk.LabelFrame(content_frame, text="Quick Statistics", font=("Arial", 14, "bold"))
        self.stats_frame.pack(fill="x", pady=20)
        
        self.stats_inner = tk.Frame(self.stats_frame)
        self.stats_inner.pack(padx=20, pady=20)
        
        # Get statistics
        total_products = len(self.db.get_all_products())
        inventory_value = self.db.get_inventory_value()
        total_invoices = len(self.db.get_all_invoices())
        pl_data = self.db.get_profit_loss()
        
        stats_text = f"Total Products: {total_products} | "
        stats_text += f"Inventory Value: ${inventory_value:.2f} | "
        stats_text += f"Total Invoices: {total_invoices} | "
        stats_text += f"Total Sales: ${pl_data['total_sales']:.2f} | "
        stats_text += f"Net Profit: ${pl_data['profit']:.2f}"
        
        self.stats_label = tk.Label(
            self.stats_inner,
            text=stats_text,
            font=("Arial", 12),
            justify=tk.LEFT
        )
        self.stats_label.pack()
        
        # Action buttons frame
        action_frame = tk.Frame(content_frame)
        action_frame.pack(fill="x", pady=10)
        
        tk.Button(
            action_frame,
            text="Backup Database",
            command=self.backup_database,
            bg="#607D8B",
            fg="white",
            font=("Arial", 10),
            padx=15,
            pady=8
        ).pack(side=tk.LEFT, padx=5)
        
        tk.Button(
            action_frame,
            text="Refresh Statistics",
            command=self.refresh_stats,
            bg="#009688",
            fg="white",
            font=("Arial", 10),
            padx=15,
            pady=8
        ).pack(side=tk.LEFT, padx=5)
        
        tk.Button(
            action_frame,
            text="Logout",
            command=self.logout,
            bg="#f44336",
            fg="white",
            font=("Arial", 10, "bold"),
            padx=15,
            pady=8
        ).pack(side=tk.RIGHT, padx=5)
    
    def create_card(self, parent, title, description, color, command):
        """Create a dashboard card widget."""
        card = tk.Frame(parent, relief=tk.RAISED, borderwidth=2, bg=color)
        
        # Card content
        content = tk.Frame(card, bg="white")
        content.pack(fill="both", expand=True, padx=2, pady=2)
        
        title_label = tk.Label(
            content,
            text=title,
            font=("Arial", 14, "bold"),
            bg="white",
            fg=color
        )
        title_label.pack(pady=10)
        
        desc_label = tk.Label(
            content,
            text=description,
            font=("Arial", 10),
            bg="white",
            justify=tk.CENTER
        )
        desc_label.pack(pady=5)
        
        button = tk.Button(
            content,
            text="Open",
            command=command,
            bg=color,
            fg="white",
            font=("Arial", 10, "bold"),
            padx=20,
            pady=8,
            cursor="hand2"
        )
        button.pack(pady=15)
        
        return card
    
    def open_inventory(self):
        """Open inventory management window."""
        InventoryWindow(self.root, self.db)
    
    def open_invoice(self):
        """Open invoice generation window."""
        InvoiceWindow(self.root, self.db, self.user['id'])
    
    def open_reports(self):
        """Open reports window."""
        ReportsWindow(self.root, self.db)
    
    def open_subscription(self):
        """Open subscription management window."""
        SubscriptionWindow(self.root, self.db, self.user['id'])
    
    def backup_database(self):
        """Create a backup of the database."""
        try:
            backup_dir = "backups"
            if not os.path.exists(backup_dir):
                os.makedirs(backup_dir)
            
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            backup_path = os.path.join(backup_dir, f"business_data_backup_{timestamp}.db")
            
            self.db.backup(backup_path)
            messagebox.showinfo("Success", f"Database backed up successfully!\nLocation: {backup_path}")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to backup database: {str(e)}")
    
    def setup_backup_schedule(self):
        """Setup automatic backup schedule (runs every hour)."""
        # This is a simple implementation - in production, use a proper scheduler
        self.root.after(3600000, self.auto_backup)  # 1 hour = 3600000 ms
    
    def auto_backup(self):
        """Perform automatic backup."""
        try:
            backup_dir = "backups"
            if not os.path.exists(backup_dir):
                os.makedirs(backup_dir)
            
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            backup_path = os.path.join(backup_dir, f"auto_backup_{timestamp}.db")
            self.db.backup(backup_path)
            
            # Keep only last 24 backups (one per hour for a day)
            backups = sorted([f for f in os.listdir(backup_dir) if f.startswith('auto_backup_')])
            if len(backups) > 24:
                for old_backup in backups[:-24]:
                    os.remove(os.path.join(backup_dir, old_backup))
        except:
            pass  # Silent fail for auto-backup
        
        # Schedule next backup
        self.root.after(3600000, self.auto_backup)
    
    def refresh_stats(self):
        """Refresh dashboard statistics."""
        # Get updated statistics
        total_products = len(self.db.get_all_products())
        inventory_value = self.db.get_inventory_value()
        total_invoices = len(self.db.get_all_invoices())
        pl_data = self.db.get_profit_loss()
        
        stats_text = f"Total Products: {total_products} | "
        stats_text += f"Inventory Value: ${inventory_value:.2f} | "
        stats_text += f"Total Invoices: {total_invoices} | "
        stats_text += f"Total Sales: ${pl_data['total_sales']:.2f} | "
        stats_text += f"Net Profit: ${pl_data['profit']:.2f}"
        
        # Update the stats label
        if hasattr(self, 'stats_label'):
            self.stats_label.config(text=stats_text)
    
    def logout(self):
        """Logout and return to login."""
        if messagebox.askyesno("Logout", "Are you sure you want to logout?"):
            self.db.close()
            self.root.destroy()

