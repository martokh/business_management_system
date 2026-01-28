"""
Subscription and licensing management window.
"""
import tkinter as tk
from tkinter import ttk, messagebox
from database import Database
from security import SecurityManager
from datetime import datetime, timedelta


class SubscriptionWindow:
    def __init__(self, parent, db: Database, user_id: int):
        """Initialize subscription management window."""
        self.parent = parent
        self.db = db
        self.user_id = user_id
        self.security = SecurityManager()
        
        self.window = tk.Toplevel(parent)
        self.window.title("Subscription & Licensing")
        self.window.geometry("650x600")
        
        self.create_widgets()
        self.load_user_info()
    
    def create_widgets(self):
        """Create subscription management UI."""
        # Title
        title_frame = tk.Frame(self.window)
        title_frame.pack(fill="x", padx=10, pady=10)
        
        tk.Label(
            title_frame,
            text="Subscription & Licensing",
            font=("Arial", 16, "bold")
        ).pack()
        
        # Current subscription info
        info_frame = tk.LabelFrame(self.window, text="Current Subscription", font=("Arial", 12, "bold"))
        info_frame.pack(fill="x", padx=10, pady=10)
        
        self.info_text = tk.Text(info_frame, font=("Arial", 10), height=8, state="disabled")
        self.info_text.pack(fill="both", expand=True, padx=10, pady=10)
        
        # License key frame
        license_frame = tk.LabelFrame(self.window, text="License Key", font=("Arial", 12, "bold"))
        license_frame.pack(fill="x", padx=10, pady=10)
        
        license_form = tk.Frame(license_frame)
        license_form.pack(padx=10, pady=10)
        
        tk.Label(license_form, text="License Key:", font=("Arial", 10)).grid(
            row=0, column=0, sticky="w", pady=5
        )
        self.license_entry = tk.Entry(license_form, font=("Arial", 10), width=40)
        self.license_entry.grid(row=0, column=1, pady=5, padx=5)
        
        tk.Button(
            license_form,
            text="Verify License",
            command=self.verify_license,
            bg="#4CAF50",
            fg="white",
            font=("Arial", 10),
            padx=10,
            pady=5
        ).grid(row=0, column=2, padx=5)
        
        # Subscription upgrade frame
        upgrade_frame = tk.LabelFrame(self.window, text="Upgrade Subscription", font=("Arial", 12, "bold"))
        upgrade_frame.pack(fill="x", padx=10, pady=10)
        
        upgrade_form = tk.Frame(upgrade_frame)
        upgrade_form.pack(padx=15, pady=15, fill="x")
        
        # Plan selection row
        plan_label = tk.Label(upgrade_form, text="Select Plan:", font=("Arial", 10, "bold"))
        plan_label.grid(row=0, column=0, sticky="w", pady=8, padx=5)
        
        self.plan_var = tk.StringVar(value="basic")
        plan_combo = ttk.Combobox(
            upgrade_form,
            textvariable=self.plan_var,
            values=["basic", "premium"],
            state="readonly",
            width=25,
            font=("Arial", 10)
        )
        plan_combo.grid(row=0, column=1, pady=8, padx=5, sticky="ew")
        
        # Plan descriptions
        plan_desc_frame = tk.Frame(upgrade_form)
        plan_desc_frame.grid(row=1, column=0, columnspan=2, pady=10, sticky="ew")
        
        plan_desc = tk.Text(plan_desc_frame, font=("Arial", 9), height=4, width=50, state="disabled", wrap=tk.WORD)
        plan_desc.pack(fill="x", padx=5)
        
        plan_desc.config(state="normal")
        plan_desc.insert("1.0", "Basic Plan: 30 days subscription\nPremium Plan: 365 days subscription")
        plan_desc.config(state="disabled")
        
        # Configure column weights
        upgrade_form.columnconfigure(1, weight=1)
        
        # Upgrade button - make it prominent
        button_frame = tk.Frame(upgrade_form)
        button_frame.grid(row=2, column=0, columnspan=2, pady=15, sticky="ew")
        
        upgrade_btn = tk.Button(
            button_frame,
            text="Upgrade Subscription",
            command=self.upgrade_subscription,
            bg="#2196F3",
            fg="white",
            font=("Arial", 12, "bold"),
            padx=30,
            pady=10,
            cursor="hand2",
            relief=tk.RAISED,
            borderwidth=2
        )
        upgrade_btn.pack(fill="x", padx=5)
    
    def load_user_info(self):
        """Load and display current user subscription information."""
        users = self.db.execute_query("SELECT * FROM users WHERE id = ?", (self.user_id,))
        if not users:
            messagebox.showerror("Error", "User not found!")
            self.window.destroy()
            return
        user = users[0]
        
        self.info_text.config(state="normal")
        self.info_text.delete("1.0", tk.END)
        
        info = f"Username: {user['username']}\n"
        info += f"License Key: {user['license_key']}\n"
        info += f"Current Plan: {user['subscription_plan'].upper()}\n"
        
        if user['subscription_expiry']:
            expiry_date = datetime.strptime(user['subscription_expiry'], '%Y-%m-%d')
            is_valid = self.security.is_subscription_valid(user['subscription_expiry'])
            status = "ACTIVE" if is_valid else "EXPIRED"
            info += f"Subscription Status: {status}\n"
            info += f"Expiry Date: {user['subscription_expiry']}\n"
            
            if is_valid:
                days_left = (expiry_date - datetime.now()).days
                info += f"Days Remaining: {days_left}\n"
            else:
                info += "⚠️ Your subscription has expired!\n"
        else:
            info += "Subscription Status: NOT SET\n"
        
        self.info_text.insert("1.0", info)
        self.info_text.config(state="disabled")
        
        # Pre-fill license entry
        self.license_entry.delete(0, tk.END)
        self.license_entry.insert(0, user['license_key'])
        
        # Set current plan as default in dropdown
        self.plan_var.set(user['subscription_plan'])
    
    def verify_license(self):
        """Verify license key."""
        license_key = self.license_entry.get().strip()
        
        if not license_key:
            messagebox.showerror("Error", "Please enter a license key!")
            return
        
        # Validate format
        if not self.security.validate_license_key(license_key):
            messagebox.showerror("Error", "Invalid license key format!")
            return
        
        # Check if license exists
        user = self.db.get_user_by_license(license_key)
        if not user:
            messagebox.showerror("Error", "License key not found!")
            return
        
        # Verify online (placeholder)
        if self.security.verify_license_online(license_key):
            messagebox.showinfo("Success", "License key verified successfully!")
            self.load_user_info()
        else:
            messagebox.showerror("Error", "License key verification failed!")
    
    def upgrade_subscription(self):
        """Upgrade user subscription."""
        plan = self.plan_var.get()
        
        if not plan:
            messagebox.showerror("Error", "Please select a subscription plan!")
            return
        
        # Get current user info
        users = self.db.execute_query("SELECT * FROM users WHERE id = ?", (self.user_id,))
        if not users:
            messagebox.showerror("Error", "User not found!")
            return
        
        current_user = users[0]
        current_plan = current_user['subscription_plan']
        
        # Check if selecting the same plan
        if plan == current_plan:
            if messagebox.askyesno("Confirm", f"You are already on the {plan.upper()} plan. Do you want to renew it?"):
                # Renew subscription - extend from current expiry or from now
                if current_user['subscription_expiry']:
                    try:
                        current_expiry = datetime.strptime(current_user['subscription_expiry'], '%Y-%m-%d')
                        if current_expiry > datetime.now():
                            # Extend from current expiry
                            if plan == 'basic':
                                new_expiry = current_expiry + timedelta(days=30)
                            else:
                                new_expiry = current_expiry + timedelta(days=365)
                        else:
                            # Start from now
                            new_expiry = datetime.now() + (timedelta(days=30) if plan == 'basic' else timedelta(days=365))
                    except:
                        new_expiry = datetime.now() + (timedelta(days=30) if plan == 'basic' else timedelta(days=365))
                else:
                    # No expiry set, start from now
                    new_expiry = datetime.now() + (timedelta(days=30) if plan == 'basic' else timedelta(days=365))
                
                expiry_date = new_expiry.strftime('%Y-%m-%d')
            else:
                return
        else:
            # Calculate new expiry date from now
            expiry_date = self.security.calculate_subscription_expiry(plan)
        
        try:
            self.db.update_user_subscription(self.user_id, plan, expiry_date)
            messagebox.showinfo("Success", f"Subscription updated to {plan.upper()} plan!\nExpiry Date: {expiry_date}")
            self.load_user_info()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to upgrade subscription: {str(e)}")

