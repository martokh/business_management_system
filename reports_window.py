"""
Reports and analytics window for generating business reports.
"""
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from database import Database
from datetime import datetime, timedelta
import os

try:
    from reportlab.lib.pagesizes import letter
    from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
    from reportlab.lib.styles import getSampleStyleSheet
    from reportlab.lib import colors
    REPORTLAB_AVAILABLE = True
except ImportError:
    REPORTLAB_AVAILABLE = False

try:
    import pandas as pd
    import openpyxl
    PANDAS_AVAILABLE = True
except ImportError:
    PANDAS_AVAILABLE = False


class ReportsWindow:
    def __init__(self, parent, db: Database):
        """Initialize reports window."""
        self.parent = parent
        self.db = db
        
        self.window = tk.Toplevel(parent)
        self.window.title("Reports and Analytics")
        self.window.geometry("800x600")
        
        self.create_widgets()
    
    def create_widgets(self):
        """Create reports UI."""
        # Title
        title_frame = tk.Frame(self.window)
        title_frame.pack(fill="x", padx=10, pady=10)
        
        tk.Label(
            title_frame,
            text="Reports and Analytics",
            font=("Arial", 16, "bold")
        ).pack(side=tk.LEFT)
        
        # Report type selection
        report_frame = tk.LabelFrame(self.window, text="Select Report Type", font=("Arial", 12, "bold"))
        report_frame.pack(fill="x", padx=10, pady=10)
        
        button_frame = tk.Frame(report_frame)
        button_frame.pack(padx=10, pady=10)
        
        tk.Button(
            button_frame,
            text="Inventory Report",
            command=self.show_inventory_report,
            bg="#4CAF50",
            fg="white",
            font=("Arial", 10, "bold"),
            width=20,
            padx=10,
            pady=10
        ).pack(side=tk.LEFT, padx=5)
        
        tk.Button(
            button_frame,
            text="Sales Report",
            command=self.show_sales_report,
            bg="#2196F3",
            fg="white",
            font=("Arial", 10, "bold"),
            width=20,
            padx=10,
            pady=10
        ).pack(side=tk.LEFT, padx=5)
        
        tk.Button(
            button_frame,
            text="Profit & Loss",
            command=self.show_profit_loss,
            bg="#FF9800",
            fg="white",
            font=("Arial", 10, "bold"),
            width=20,
            padx=10,
            pady=10
        ).pack(side=tk.LEFT, padx=5)
        
        # Date range selection
        date_frame = tk.LabelFrame(self.window, text="Date Range (Optional)", font=("Arial", 12, "bold"))
        date_frame.pack(fill="x", padx=10, pady=10)
        
        date_form = tk.Frame(date_frame)
        date_form.pack(padx=10, pady=10)
        
        tk.Label(date_form, text="From:", font=("Arial", 10)).grid(row=0, column=0, padx=5)
        self.start_date_entry = tk.Entry(date_form, font=("Arial", 10), width=15)
        self.start_date_entry.grid(row=0, column=1, padx=5)
        self.start_date_entry.insert(0, (datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d'))
        
        tk.Label(date_form, text="To:", font=("Arial", 10)).grid(row=0, column=2, padx=5)
        self.end_date_entry = tk.Entry(date_form, font=("Arial", 10), width=15)
        self.end_date_entry.grid(row=0, column=3, padx=5)
        self.end_date_entry.insert(0, datetime.now().strftime('%Y-%m-%d'))
        
        # Report display area
        display_frame = tk.LabelFrame(self.window, text="Report Preview", font=("Arial", 12, "bold"))
        display_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Create a frame for text and vertical scrollbar
        text_frame = tk.Frame(display_frame)
        text_frame.pack(fill="both", expand=True)
        
        # Scrollbars
        scrollbar_y = ttk.Scrollbar(text_frame, orient="vertical")
        scrollbar_x = ttk.Scrollbar(display_frame, orient="horizontal")
        
        # Text widget for report display
        self.report_text = tk.Text(
            text_frame,
            font=("Courier", 10),
            yscrollcommand=scrollbar_y.set,
            xscrollcommand=scrollbar_x.set,
            wrap=tk.NONE
        )
        
        scrollbar_y.config(command=self.report_text.yview)
        scrollbar_x.config(command=self.report_text.xview)
        
        self.report_text.pack(side=tk.LEFT, fill="both", expand=True)
        scrollbar_y.pack(side=tk.RIGHT, fill="y")
        scrollbar_x.pack(side=tk.BOTTOM, fill="x")
        
        # Export buttons
        export_frame = tk.Frame(self.window)
        export_frame.pack(fill="x", padx=10, pady=10)
        
        tk.Button(
            export_frame,
            text="Export as PDF",
            command=self.export_pdf,
            bg="#f44336",
            fg="white",
            font=("Arial", 10),
            padx=10,
            pady=5
        ).pack(side=tk.LEFT, padx=5)
        
        tk.Button(
            export_frame,
            text="Export as Excel",
            command=self.export_excel,
            bg="#4CAF50",
            fg="white",
            font=("Arial", 10),
            padx=10,
            pady=5
        ).pack(side=tk.LEFT, padx=5)
        
        self.current_report_data = None
        self.current_report_type = None
    
    def get_date_range(self):
        """Get date range from entries."""
        try:
            start_date = self.start_date_entry.get().strip()
            end_date = self.end_date_entry.get().strip()
            return (start_date if start_date else None, end_date if end_date else None)
        except:
            return (None, None)
    
    def show_inventory_report(self):
        """Display inventory report."""
        self.current_report_type = "inventory"
        products = self.db.get_all_products()
        total_value = self.db.get_inventory_value()
        
        report = "=" * 80 + "\n"
        report += "INVENTORY REPORT\n"
        report += f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
        report += "=" * 80 + "\n\n"
        
        report += f"{'ID':<5} {'Product Name':<30} {'Qty':<10} {'Price':<15} {'Value':<15}\n"
        report += "-" * 80 + "\n"
        
        for product in products:
            value = product['quantity'] * product['unit_price']
            report += f"{product['id']:<5} {product['name']:<30} {product['quantity']:<10} "
            report += f"${product['unit_price']:<14.2f} ${value:<14.2f}\n"
        
        report += "-" * 80 + "\n"
        report += f"{'TOTAL INVENTORY VALUE':<60} ${total_value:<14.2f}\n"
        report += "=" * 80 + "\n"
        
        self.report_text.delete("1.0", tk.END)
        self.report_text.insert("1.0", report)
        
        self.current_report_data = {
            'type': 'inventory',
            'products': products,
            'total_value': total_value
        }
    
    def show_sales_report(self):
        """Display sales report."""
        self.current_report_type = "sales"
        start_date, end_date = self.get_date_range()
        sales = self.db.get_sales_report(start_date, end_date)
        
        report = "=" * 100 + "\n"
        report += "SALES REPORT\n"
        report += f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
        if start_date and end_date:
            report += f"Period: {start_date} to {end_date}\n"
        report += "=" * 100 + "\n\n"
        
        report += f"{'ID':<5} {'Invoice ID':<12} {'Product ID':<12} {'Qty':<8} {'Price':<12} {'Total':<15} {'Date':<20}\n"
        report += "-" * 100 + "\n"
        
        total_sales = 0.0
        for sale in sales:
            total_sales += sale['total_amount']
            report += f"{sale['id']:<5} {sale['invoice_id']:<12} {sale['product_id']:<12} "
            report += f"{sale['quantity']:<8} ${sale['unit_price']:<11.2f} ${sale['total_amount']:<14.2f} "
            report += f"{sale['sale_date']:<20}\n"
        
        report += "-" * 100 + "\n"
        report += f"{'TOTAL SALES':<60} ${total_sales:<14.2f}\n"
        report += "=" * 100 + "\n"
        
        self.report_text.delete("1.0", tk.END)
        self.report_text.insert("1.0", report)
        
        self.current_report_data = {
            'type': 'sales',
            'sales': sales,
            'total_sales': total_sales,
            'start_date': start_date,
            'end_date': end_date
        }
    
    def show_profit_loss(self):
        """Display profit and loss statement."""
        self.current_report_type = "profit_loss"
        start_date, end_date = self.get_date_range()
        pl_data = self.db.get_profit_loss(start_date, end_date)
        
        report = "=" * 80 + "\n"
        report += "PROFIT & LOSS STATEMENT\n"
        report += f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
        if start_date and end_date:
            report += f"Period: {start_date} to {end_date}\n"
        report += "=" * 80 + "\n\n"
        
        report += f"Total Sales:        ${pl_data['total_sales']:>15.2f}\n"
        report += f"Total Cost:         ${pl_data['total_cost']:>15.2f}\n"
        report += "-" * 80 + "\n"
        report += f"Net Profit:         ${pl_data['profit']:>15.2f}\n"
        report += f"Profit Margin:      {pl_data['profit_margin']:>14.2f}%\n"
        report += "=" * 80 + "\n"
        
        self.report_text.delete("1.0", tk.END)
        self.report_text.insert("1.0", report)
        
        self.current_report_data = {
            'type': 'profit_loss',
            'data': pl_data,
            'start_date': start_date,
            'end_date': end_date
        }
    
    def export_pdf(self):
        """Export current report as PDF."""
        if not REPORTLAB_AVAILABLE:
            messagebox.showerror("Error", "reportlab library not installed! Please install it using: pip install reportlab")
            return
        
        if not self.current_report_data:
            messagebox.showwarning("Warning", "No report to export! Please generate a report first.")
            return
        
        filename = filedialog.asksaveasfilename(
            defaultextension=".pdf",
            filetypes=[("PDF files", "*.pdf")]
        )
        
        if not filename:
            return
        
        try:
            doc = SimpleDocTemplate(filename, pagesize=letter)
            story = []
            styles = getSampleStyleSheet()
            
            # Title
            title = Paragraph(f"<b>{self.current_report_type.upper().replace('_', ' ')} REPORT</b>", styles['Title'])
            story.append(title)
            story.append(Spacer(1, 12))
            
            # Date
            date_text = Paragraph(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", styles['Normal'])
            story.append(date_text)
            story.append(Spacer(1, 12))
            
            if self.current_report_type == "inventory":
                data = [['ID', 'Product Name', 'Quantity', 'Unit Price', 'Total Value']]
                for product in self.current_report_data['products']:
                    value = product['quantity'] * product['unit_price']
                    data.append([
                        str(product['id']),
                        product['name'],
                        str(product['quantity']),
                        f"${product['unit_price']:.2f}",
                        f"${value:.2f}"
                    ])
                data.append(['', '', '', 'TOTAL:', f"${self.current_report_data['total_value']:.2f}"])
                
                table = Table(data)
                table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                    ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                    ('FONTSIZE', (0, 0), (-1, 0), 12),
                    ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                    ('BACKGROUND', (0, 1), (-1, -2), colors.beige),
                    ('GRID', (0, 0), (-1, -1), 1, colors.black)
                ]))
                story.append(table)
            
            elif self.current_report_type == "sales":
                data = [['ID', 'Invoice ID', 'Product ID', 'Quantity', 'Unit Price', 'Total Amount', 'Sale Date']]
                for sale in self.current_report_data['sales']:
                    data.append([
                        str(sale['id']),
                        str(sale['invoice_id']),
                        str(sale['product_id']),
                        str(sale['quantity']),
                        f"${sale['unit_price']:.2f}",
                        f"${sale['total_amount']:.2f}",
                        str(sale['sale_date'])
                    ])
                data.append(['', '', '', '', '', 'TOTAL:', f"${self.current_report_data['total_sales']:.2f}"])
                
                table = Table(data)
                table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                    ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                    ('FONTSIZE', (0, 0), (-1, 0), 12),
                    ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                    ('BACKGROUND', (0, 1), (-1, -2), colors.beige),
                    ('GRID', (0, 0), (-1, -1), 1, colors.black)
                ]))
                story.append(table)
            
            elif self.current_report_type == "profit_loss":
                pl = self.current_report_data['data']
                data = [
                    ['Item', 'Amount'],
                    ['Total Sales', f"${pl['total_sales']:.2f}"],
                    ['Total Cost', f"${pl['total_cost']:.2f}"],
                    ['Net Profit', f"${pl['profit']:.2f}"],
                    ['Profit Margin', f"{pl['profit_margin']:.2f}%"]
                ]
                
                table = Table(data)
                table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                    ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                    ('FONTSIZE', (0, 0), (-1, 0), 12),
                    ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                    ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                    ('GRID', (0, 0), (-1, -1), 1, colors.black)
                ]))
                story.append(table)
            
            doc.build(story)
            messagebox.showinfo("Success", f"Report exported successfully to {filename}")
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to export PDF: {str(e)}")
    
    def export_excel(self):
        """Export current report as Excel."""
        if not PANDAS_AVAILABLE:
            messagebox.showerror("Error", "pandas and openpyxl libraries not installed! Please install them using: pip install pandas openpyxl")
            return
        
        if not self.current_report_data:
            messagebox.showwarning("Warning", "No report to export! Please generate a report first.")
            return
        
        filename = filedialog.asksaveasfilename(
            defaultextension=".xlsx",
            filetypes=[("Excel files", "*.xlsx")]
        )
        
        if not filename:
            return
        
        try:
            if self.current_report_type == "inventory":
                data = []
                for product in self.current_report_data['products']:
                    data.append({
                        'ID': product['id'],
                        'Product Name': product['name'],
                        'Description': product['description'],
                        'Quantity': product['quantity'],
                        'Unit Price': product['unit_price'],
                        'Total Value': product['quantity'] * product['unit_price']
                    })
                df = pd.DataFrame(data)
                df.loc[len(df)] = ['', '', '', '', 'TOTAL:', self.current_report_data['total_value']]
            
            elif self.current_report_type == "sales":
                data = []
                for sale in self.current_report_data['sales']:
                    data.append({
                        'ID': sale['id'],
                        'Invoice ID': sale['invoice_id'],
                        'Product ID': sale['product_id'],
                        'Quantity': sale['quantity'],
                        'Unit Price': sale['unit_price'],
                        'Total Amount': sale['total_amount'],
                        'Sale Date': sale['sale_date']
                    })
                df = pd.DataFrame(data)
                # Add total row with correct column order
                if len(df) > 0:
                    df.loc[len(df)] = {
                        'ID': '',
                        'Invoice ID': '',
                        'Product ID': '',
                        'Quantity': '',
                        'Unit Price': '',
                        'Total Amount': self.current_report_data['total_sales'],
                        'Sale Date': 'TOTAL:'
                    }
            
            elif self.current_report_type == "profit_loss":
                pl = self.current_report_data['data']
                df = pd.DataFrame({
                    'Item': ['Total Sales', 'Total Cost', 'Net Profit', 'Profit Margin %'],
                    'Amount': [
                        pl['total_sales'],
                        pl['total_cost'],
                        pl['profit'],
                        pl['profit_margin']
                    ]
                })
            
            df.to_excel(filename, index=False, sheet_name='Report')
            messagebox.showinfo("Success", f"Report exported successfully to {filename}")
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to export Excel: {str(e)}")

