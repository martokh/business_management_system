"""
Security module for encryption, password hashing, and license validation.
"""
import hashlib
import secrets
from datetime import datetime, timedelta
from cryptography.fernet import Fernet
import os


class SecurityManager:
    def __init__(self, key_file: str = "encryption.key"):
        """Initialize security manager with encryption key."""
        self.key_file = key_file
        self.cipher = self._get_or_create_cipher()
    
    def _get_or_create_cipher(self) -> Fernet:
        """Get existing encryption key or create a new one."""
        if os.path.exists(self.key_file):
            with open(self.key_file, 'rb') as f:
                key = f.read()
        else:
            key = Fernet.generate_key()
            with open(self.key_file, 'wb') as f:
                f.write(key)
        return Fernet(key)
    
    def hash_password(self, password: str) -> str:
        """Hash a password using SHA-256 with salt."""
        salt = secrets.token_hex(16)
        password_hash = hashlib.sha256((password + salt).encode()).hexdigest()
        return f"{salt}:{password_hash}"
    
    def verify_password(self, password: str, password_hash: str) -> bool:
        """Verify a password against its hash."""
        try:
            salt, stored_hash = password_hash.split(':')
            computed_hash = hashlib.sha256((password + salt).encode()).hexdigest()
            return computed_hash == stored_hash
        except:
            return False
    
    def encrypt_data(self, data: str) -> str:
        """Encrypt sensitive data."""
        return self.cipher.encrypt(data.encode()).decode()
    
    def decrypt_data(self, encrypted_data: str) -> str:
        """Decrypt sensitive data."""
        try:
            return self.cipher.decrypt(encrypted_data.encode()).decode()
        except:
            return ""
    
    def generate_license_key(self, username: str) -> str:
        """Generate a unique license key for a user."""
        # Simple license key generation (can be enhanced)
        timestamp = str(int(datetime.now().timestamp()))
        combined = f"{username}:{timestamp}:{secrets.token_hex(8)}"
        key_hash = hashlib.sha256(combined.encode()).hexdigest()[:16]  # Use only 16 chars for 4 parts
        # Format as XXXX-XXXX-XXXX-XXXX (4 parts of 4 characters each)
        return '-'.join([key_hash[i:i+4] for i in range(0, 16, 4)]).upper()
    
    def validate_license_key(self, license_key: str) -> bool:
        """Validate license key format."""
        if not license_key:
            return False
        
        # Strip whitespace
        license_key = license_key.strip()
        
        # Basic validation - check format XXXX-XXXX-XXXX-XXXX
        parts = license_key.split('-')
        if len(parts) != 4:
            return False
        
        for part in parts:
            # Each part should be exactly 4 characters
            if len(part) != 4:
                return False
            # Each part should contain only hexadecimal characters (0-9, A-F)
            if not all(c in '0123456789ABCDEFabcdef' for c in part):
                return False
        
        return True
    
    def verify_license_online(self, license_key: str) -> bool:
        """Verify license key online (placeholder for actual API call)."""
        # In a real implementation, this would make an API call to verify the license
        # For now, we'll do basic format validation
        return self.validate_license_key(license_key)
    
    def calculate_subscription_expiry(self, plan: str) -> str:
        """Calculate subscription expiry date based on plan."""
        today = datetime.now()
        if plan == 'basic':
            expiry = today + timedelta(days=30)  # 1 month
        elif plan == 'premium':
            expiry = today + timedelta(days=365)  # 1 year
        else:
            expiry = today + timedelta(days=30)
        return expiry.strftime('%Y-%m-%d')
    
    def is_subscription_valid(self, expiry_date: str) -> bool:
        """Check if subscription is still valid."""
        try:
            expiry = datetime.strptime(expiry_date, '%Y-%m-%d')
            return datetime.now() < expiry
        except:
            return False

