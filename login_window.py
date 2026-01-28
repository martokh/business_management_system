"""
Login window module for user authentication and license verification.
"""
import tkinter as tk
from tkinter import ttk, messagebox
from database import Database
from security import SecurityManager


class LoginWindow:
    def __init__(self, root, on_login_success):
        """Initialize login window."""
        self.root = root
        self.on_login_success = on_login_success
        self.db = Database()
        self.security = SecurityManager()
        
        self.window = tk.Toplevel(root)
        self.window.title("Business Management System - Login")
        self.window.geometry("400x300")
        self.window.resizable(False, False)
        
        # Center the window
        self.center_window()
        
        # Create UI
        self.create_widgets()
        
        # Check if this is first run (no users exist)
        if not self.has_users():
            self.show_registration()
    
    def center_window(self):
        """Center the window on screen."""
        self.window.update_idletasks()
        width = self.window.winfo_width()
        height = self.window.winfo_height()
        x = (self.window.winfo_screenwidth() // 2) - (width // 2)
        y = (self.window.winfo_screenheight() // 2) - (height // 2)
        self.window.geometry(f'{width}x{height}+{x}+{y}')
    
    def has_users(self) -> bool:
        """Check if any users exist in the database."""
        users = self.db.execute_query("SELECT COUNT(*) as count FROM users")
        if users and len(users) > 0:
            return users[0]['count'] > 0
        return False
    
    def create_widgets(self):
        """Create login form widgets."""
        # Title
        title_label = tk.Label(
            self.window, 
            text="Business Management System",
            font=("Arial", 16, "bold")
        )
        title_label.pack(pady=20)
        
        # Login frame
        login_frame = tk.Frame(self.window)
        login_frame.pack(pady=20, padx=40, fill="both", expand=True)
        
        # Username
        tk.Label(login_frame, text="Username:", font=("Arial", 10)).grid(
            row=0, column=0, sticky="w", pady=10
        )
        self.username_entry = tk.Entry(login_frame, font=("Arial", 10), width=25)
        self.username_entry.grid(row=0, column=1, pady=10, padx=10)
        
        # Password
        tk.Label(login_frame, text="Password:", font=("Arial", 10)).grid(
            row=1, column=0, sticky="w", pady=10
        )
        self.password_entry = tk.Entry(login_frame, font=("Arial", 10), width=25, show="*")
        self.password_entry.grid(row=1, column=1, pady=10, padx=10)
        
        # License Key
        tk.Label(login_frame, text="License Key:", font=("Arial", 10)).grid(
            row=2, column=0, sticky="w", pady=10
        )
        self.license_entry = tk.Entry(login_frame, font=("Arial", 10), width=25)
        self.license_entry.grid(row=2, column=1, pady=10, padx=10)
        
        # Buttons
        button_frame = tk.Frame(login_frame)
        button_frame.grid(row=3, column=0, columnspan=2, pady=20)
        
        login_btn = tk.Button(
            button_frame, 
            text="Login", 
            command=self.login,
            bg="#4CAF50",
            fg="white",
            font=("Arial", 10, "bold"),
            width=12,
            padx=10,
            pady=5
        )
        login_btn.pack(side=tk.LEFT, padx=5)
        
        register_btn = tk.Button(
            button_frame,
            text="Register",
            command=self.show_registration,
            bg="#2196F3",
            fg="white",
            font=("Arial", 10, "bold"),
            width=12,
            padx=10,
            pady=5
        )
        register_btn.pack(side=tk.LEFT, padx=5)
        
        # Bind Enter key
        self.password_entry.bind('<Return>', lambda e: self.login())
    
    def show_registration(self):
        """Show registration window."""
        reg_window = tk.Toplevel(self.window)
        reg_window.title("Register New User")
        reg_window.geometry("500x550")
        reg_window.resizable(False, False)
        
        # Center window
        reg_window.update_idletasks()
        width = reg_window.winfo_width()
        height = reg_window.winfo_height()
        x = (reg_window.winfo_screenwidth() // 2) - (width // 2)
        y = (reg_window.winfo_screenheight() // 2) - (height // 2)
        reg_window.geometry(f'{width}x{height}+{x}+{y}')
        
        # Registration form
        title_label = tk.Label(reg_window, text="Register New User", font=("Arial", 16, "bold"))
        title_label.pack(pady=15)
        
        # Main form frame with scrollable area if needed
        main_frame = tk.Frame(reg_window)
        main_frame.pack(pady=10, padx=30, fill="both", expand=True)
        
        form_frame = tk.Frame(main_frame)
        form_frame.pack(pady=10, fill="both", expand=True)
        
        # Username
        tk.Label(form_frame, text="Username:", font=("Arial", 10, "bold")).grid(
            row=0, column=0, sticky="w", pady=8, padx=5
        )
        username_entry = tk.Entry(form_frame, font=("Arial", 10), width=30)
        username_entry.grid(row=0, column=1, columnspan=2, pady=8, padx=5, sticky="ew")
        
        # Password
        tk.Label(form_frame, text="Password:", font=("Arial", 10, "bold")).grid(
            row=1, column=0, sticky="w", pady=8, padx=5
        )
        password_entry = tk.Entry(form_frame, font=("Arial", 10), width=30, show="*")
        password_entry.grid(row=1, column=1, columnspan=2, pady=8, padx=5, sticky="ew")
        
        # Confirm Password
        tk.Label(form_frame, text="Confirm Password:", font=("Arial", 10, "bold")).grid(
            row=2, column=0, sticky="w", pady=8, padx=5
        )
        confirm_entry = tk.Entry(form_frame, font=("Arial", 10), width=30, show="*")
        confirm_entry.grid(row=2, column=1, columnspan=2, pady=8, padx=5, sticky="ew")
        
        # Subscription Plan
        tk.Label(form_frame, text="Subscription Plan:", font=("Arial", 10, "bold")).grid(
            row=3, column=0, sticky="w", pady=8, padx=5
        )
        plan_var = tk.StringVar(value="basic")
        plan_combo = ttk.Combobox(form_frame, textvariable=plan_var, 
                                 values=["basic", "premium"], state="readonly", width=27)
        plan_combo.grid(row=3, column=1, columnspan=2, pady=8, padx=5, sticky="ew")
        
        # License Key section with better layout
        license_label = tk.Label(form_frame, text="License Key:", font=("Arial", 10, "bold"))
        license_label.grid(row=4, column=0, sticky="w", pady=8, padx=5)
        
        # Frame for license entry and button
        license_frame = tk.Frame(form_frame)
        license_frame.grid(row=4, column=1, columnspan=2, pady=8, padx=5, sticky="ew")
        
        license_entry = tk.Entry(license_frame, font=("Arial", 10), width=20, state="readonly")
        license_entry.pack(side=tk.LEFT, padx=(0, 5), fill="x", expand=True)
        
        def generate_license():
            username = username_entry.get().strip()
            if not username:
                messagebox.showwarning("Warning", "Please enter a username first!")
                username_entry.focus()
                return
            license_key = self.security.generate_license_key(username).strip()
            # Validate the generated key
            if not self.security.validate_license_key(license_key):
                messagebox.showerror("Error", f"Generated license key is invalid: {license_key}")
                return
            license_entry.config(state="normal")
            license_entry.delete(0, tk.END)
            license_entry.insert(0, license_key)
            license_entry.config(state="readonly")
            messagebox.showinfo("Success", f"License key generated successfully!\n{license_key}")
        
        generate_btn = tk.Button(
            license_frame,
            text="Generate License",
            command=generate_license,
            bg="#FF9800",
            fg="white",
            font=("Arial", 10, "bold"),
            padx=15,
            pady=3,
            cursor="hand2"
        )
        generate_btn.pack(side=tk.LEFT)
        
        # Configure column weights for proper resizing
        form_frame.columnconfigure(1, weight=1)
        
        # Register button
        button_frame = tk.Frame(main_frame)
        button_frame.pack(pady=20)
        
        def register():
            username = username_entry.get().strip()
            password = password_entry.get()
            confirm = confirm_entry.get()
            plan = plan_var.get()
            license_key = license_entry.get().strip()
            
            if not username or not password:
                messagebox.showerror("Error", "Username and password are required!")
                return
            
            if password != confirm:
                messagebox.showerror("Error", "Passwords do not match!")
                return
            
            if not license_key:
                messagebox.showerror("Error", "Please generate a license key!")
                return
            
            # Check if username exists
            if self.db.get_user_by_username(username):
                messagebox.showerror("Error", "Username already exists!")
                return
            
            # Validate license key format first
            if not self.security.validate_license_key(license_key):
                messagebox.showerror("Error", f"Invalid license key format!\nGenerated key: {license_key}\nPlease generate a new license key.")
                return
            
            # Check if license key exists
            if self.db.get_user_by_license(license_key):
                messagebox.showerror("Error", "License key already in use!")
                return
            
            # Create user
            password_hash = self.security.hash_password(password)
            expiry_date = self.security.calculate_subscription_expiry(plan)
            
            try:
                self.db.add_user(username, password_hash, license_key, plan, expiry_date)
                messagebox.showinfo("Success", "Registration successful! You can now login.")
                reg_window.destroy()
            except Exception as e:
                messagebox.showerror("Error", f"Registration failed: {str(e)}")
        
        register_btn = tk.Button(
            button_frame,
            text="Register",
            command=register,
            bg="#4CAF50",
            fg="white",
            font=("Arial", 12, "bold"),
            width=20,
            padx=20,
            pady=8,
            cursor="hand2"
        )
        register_btn.pack()
    
    def login(self):
        """Handle login attempt."""
        username = self.username_entry.get()
        password = self.password_entry.get()
        license_key = self.license_entry.get()
        
        if not username or not password:
            messagebox.showerror("Error", "Please enter username and password!")
            return
        
        # Get user from database
        user = self.db.get_user_by_username(username)
        
        if not user:
            messagebox.showerror("Error", "Invalid username or password!")
            return
        
        # Verify password
        if not self.security.verify_password(password, user['password_hash']):
            messagebox.showerror("Error", "Invalid username or password!")
            return
        
        # Verify license key
        if license_key and license_key != user['license_key']:
            messagebox.showerror("Error", "Invalid license key!")
            return
        
        # Check subscription status
        if user['subscription_expiry']:
            if not self.security.is_subscription_valid(user['subscription_expiry']):
                messagebox.showerror("Error", "Your subscription has expired! Please renew.")
                return
        
        # Check if user is active
        if not user['is_active']:
            messagebox.showerror("Error", "Your account has been deactivated!")
            return
        
        # Login successful
        self.window.destroy()
        self.on_login_success(user)

