# Business Management System

A comprehensive Python desktop application for managing business operations including inventory, invoicing, reporting, and subscription management.

## Features

### 🔐 Login System
- Secure user authentication with password hashing
- License key verification
- User registration with subscription plans
- Subscription expiry checking

### 📦 Inventory Management
- Add, edit, and delete products
- Track product quantities and prices
- View total inventory value
- Real-time inventory updates

### 📄 Invoice Generation
- Create invoices from inventory products
- Automatic total calculation
- Customer information management
- Automatic stock deduction upon invoice creation
- Sales recording for reporting

### 📊 Reports and Analytics
- **Inventory Report**: Complete inventory listing with values
- **Sales Report**: Detailed sales transactions
- **Profit & Loss Statement**: Financial performance analysis
- Export reports to PDF or Excel formats
- Date range filtering for reports

### 💳 Subscription and Licensing
- Multiple subscription plans (Basic, Premium)
- License key generation and validation
- Subscription status tracking
- Plan upgrade functionality
- Online license verification (placeholder for API integration)

### 🔒 Security Features
- Password encryption using SHA-256 with salt
- Data encryption for sensitive information
- Secure license key validation
- Automatic database backups

### 💾 Database Management
- SQLite database for local storage
- Automatic backup system (hourly)
- Manual backup functionality
- Data persistence across sessions

## Installation

### Prerequisites
- Python 3.7 or higher
- pip package manager

### Setup Steps

1. **Clone or download the project**
   ```bash
   cd data_project
   ```

2. **Install required dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the application**
   ```bash
   python main.py
   ```

## Usage

### First Time Setup

1. When you first run the application, you'll see a registration form
2. Create a new user account:
   - Enter a username and password
   - Select a subscription plan (Basic or Premium)
   - Click "Generate License" to create a license key
   - Click "Register" to create your account

### Daily Operations

1. **Login**: Enter your username, password, and license key
2. **Manage Inventory**: Add products with names, descriptions, quantities, and prices
3. **Create Invoices**: Select products, add quantities, enter customer details, and generate invoices
4. **View Reports**: Generate inventory, sales, or profit & loss reports
5. **Export Data**: Export reports as PDF or Excel files
6. **Manage Subscription**: View subscription status and upgrade plans

## Project Structure

```
data_project/
├── main.py                 # Application entry point
├── database.py             # Database operations
├── security.py             # Security and encryption
├── login_window.py         # Login and registration UI
├── main_dashboard.py       # Main dashboard UI
├── inventory_window.py     # Inventory management UI
├── invoice_window.py       # Invoice generation UI
├── reports_window.py       # Reports and analytics UI
├── subscription_window.py  # Subscription management UI
├── requirements.txt        # Python dependencies
├── README.md              # This file
├── business_data.db       # SQLite database (created on first run)
├── encryption.key         # Encryption key (created on first run)
└── backups/               # Database backups directory
```

## Database Schema

- **users**: User accounts and subscription information
- **products**: Inventory products
- **invoices**: Invoice records
- **invoice_items**: Items in each invoice
- **sales**: Sales transaction records

## Security Notes

- Passwords are hashed using SHA-256 with salt
- Sensitive data can be encrypted using Fernet encryption
- License keys are validated for format and uniqueness
- Database backups are created automatically and manually

## Subscription Plans

- **Basic Plan**: 30-day subscription
- **Premium Plan**: 365-day subscription

## Backup System

- Automatic backups run every hour
- Manual backups can be created from the dashboard
- Backups are stored in the `backups/` directory
- Only the last 24 automatic backups are kept

## Troubleshooting

### Import Errors
If you encounter import errors, make sure all dependencies are installed:
```bash
pip install -r requirements.txt
```

### Database Errors
If you encounter database errors, check that the application has write permissions in the project directory.

### License Verification
The license verification includes online verification placeholder. In a production environment, this would connect to a license server API.

## Future Enhancements

- Online license verification API integration
- Multi-user support with role-based access
- Advanced reporting with charts and graphs
- Email invoice delivery
- Barcode scanning for inventory
- Cloud backup integration
- Mobile app companion

## License

This is a business management system application. Ensure proper licensing for commercial use.

## Support

For issues or questions, please refer to the code documentation or contact your system administrator.

