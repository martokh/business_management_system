"""
Main entry point for the Business Management System.
"""
import tkinter as tk
from login_window import LoginWindow
from main_dashboard import MainDashboard


class BusinessManagementApp:
    def __init__(self):
        """Initialize the application."""
        self.root = tk.Tk()
        self.current_user = None
        self.show_login()
    
    def show_login(self):
        """Show login window."""
        # Clear root window
        for widget in self.root.winfo_children():
            widget.destroy()
        
        # Show login window
        LoginWindow(self.root, self.on_login_success)
    
    def on_login_success(self, user):
        """Handle successful login."""
        self.current_user = user
        # Clear root window
        for widget in self.root.winfo_children():
            widget.destroy()
        
        # Show main dashboard
        MainDashboard(self.root, user)
    
    def run(self):
        """Run the application."""
        self.root.mainloop()


if __name__ == "__main__":
    app = BusinessManagementApp()
    app.run()

