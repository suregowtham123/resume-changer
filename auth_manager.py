"""
User Authentication Module
Handles user registration, login, OTP verification
"""
import os
import random
import string
from datetime import datetime, timedelta
from typing import Optional, Dict
import hashlib
import json
from pathlib import Path

class AuthManager:
    """Manage user authentication without database (file-based for demo)"""
    
    def __init__(self, users_file: str = "users.json"):
        self.users_file = Path(users_file)
        self.users = self._load_users()
        self.otp_expiry_minutes = 10
    
    def _load_users(self) -> Dict:
        """Load users from JSON file"""
        if self.users_file.exists():
            with open(self.users_file, 'r') as f:
                return json.load(f)
        return {}
    
    def _save_users(self):
        """Save users to JSON file"""
        with open(self.users_file, 'w') as f:
            json.dump(self.users, f, indent=2)
    
    def _hash_password(self, password: str) -> str:
        """Hash password using SHA256"""
        return hashlib.sha256(password.encode()).hexdigest()
    
    def _generate_otp(self) -> str:
        """Generate 6-digit OTP"""
        return ''.join(random.choices(string.digits, k=6))
    
    def register_user(self, email: str, password: str, send_email: bool = True) -> Dict:
        """Register a new user"""
        # Check if user already exists
        if email in self.users:
            return {
                "success": False,
                "message": "Email already registered"
            }
        
        # Generate OTP
        otp = self._generate_otp()
        otp_expires = (datetime.now() + timedelta(minutes=self.otp_expiry_minutes)).isoformat()
        
        # Create user
        self.users[email] = {
            "password_hash": self._hash_password(password),
            "verified": False,
            "otp": otp,
            "otp_expires": otp_expires,
            "created_at": datetime.now().isoformat(),
            "resumes": []
        }
        
        self._save_users()
        
        # Try to send OTP via email
        email_sent = False
        email_message = ""
        
        if send_email:
            try:
                from email_config import email_config
                if email_config.is_configured():
                    email_sent, email_message = email_config.send_otp_email(email, otp)
                else:
                    email_message = "Email service not configured"
            except ImportError:
                email_message = "Email module not available"
        
        # Build response
        response = {
            "success": True,
            "message": "Registration successful. Please verify with OTP.",
            "email": email,
            "email_sent": email_sent
        }
        
        # In demo mode or if email failed, include OTP in response
        if not email_sent:
            response["otp"] = otp
            response["message"] += f" Email sending failed: {email_message}. OTP: {otp}"
        
        return response
    
    def verify_otp(self, email: str, otp: str) -> Dict:
        """Verify OTP for user"""
        if email not in self.users:
            return {
                "success": False,
                "message": "User not found"
            }
        
        user = self.users[email]
        
        # Check if OTP expired
        if datetime.now() > datetime.fromisoformat(user["otp_expires"]):
            return {
                "success": False,
                "message": "OTP expired. Please request a new one."
            }
        
        # Verify OTP
        if user["otp"] != otp:
            return {
                "success": False,
                "message": "Invalid OTP"
            }
        
        # Mark user as verified
        user["verified"] = True
        user["otp"] = None
        self._save_users()
        
        return {
            "success": True,
            "message": "Email verified successfully! You can now login."
        }
    
    def login(self, email: str, password: str) -> Dict:
        """Login user"""
        if email not in self.users:
            return {
                "success": False,
                "message": "Invalid email or password"
            }
        
        user = self.users[email]
        
        # Check if verified
        if not user["verified"]:
            return {
                "success": False,
                "message": "Please verify your email first"
            }
        
        # Check password
        if user["password_hash"] != self._hash_password(password):
            return {
                "success": False,
                "message": "Invalid email or password"
            }
        
        # Generate session token (simple for demo)
        session_token = hashlib.sha256(f"{email}{datetime.now().isoformat()}".encode()).hexdigest()
        
        return {
            "success": True,
            "message": "Login successful",
            "session_token": session_token,
            "email": email
        }
    
    def resend_otp(self, email: str, send_email: bool = True) -> Dict:
        """Resend OTP to user"""
        if email not in self.users:
            return {
                "success": False,
                "message": "User not found"
            }
        
        user = self.users[email]
        
        if user["verified"]:
            return {
                "success": False,
                "message": "User already verified"
            }
        
        # Generate new OTP
        otp = self._generate_otp()
        otp_expires = (datetime.now() + timedelta(minutes=self.otp_expiry_minutes)).isoformat()
        
        user["otp"] = otp
        user["otp_expires"] = otp_expires
        self._save_users()
        
        # Try to send OTP via email
        email_sent = False
        email_message = ""
        
        if send_email:
            try:
                from email_config import email_config
                if email_config.is_configured():
                    email_sent, email_message = email_config.send_otp_email(email, otp)
                else:
                    email_message = "Email service not configured"
            except ImportError:
                email_message = "Email module not available"
        
        # Build response
        response = {
            "success": True,
            "message": "New OTP sent to your email" if email_sent else "New OTP generated",
            "email_sent": email_sent
        }
        
        # In demo mode or if email failed, include OTP in response
        if not email_sent:
            response["otp"] = otp
            response["message"] += f" (Email not configured. OTP: {otp})"
        
        return response
    
    def add_resume_to_user(self, email: str, resume_data: Dict):
        """Add resume processing record to user"""
        if email in self.users:
            self.users[email]["resumes"].append({
                **resume_data,
                "processed_at": datetime.now().isoformat()
            })
            self._save_users()
    
    def get_user_resumes(self, email: str) -> list:
        """Get all resumes for user"""
        if email in self.users:
            return self.users[email]["resumes"]
        return []


# Email sending utility (for production)
class EmailSender:
    """Send OTP emails (placeholder for production)"""
    
    @staticmethod
    def send_otp_email(email: str, otp: str) -> bool:
        """
        Send OTP to user's email
        
        In production, integrate with:
        - SendGrid
        - AWS SES
        - SMTP server
        - Mailgun
        """
        print(f"[EMAIL] Sending OTP {otp} to {email}")
        
        # Production implementation:
        # import smtplib
        # from email.mime.text import MIMEText
        # 
        # msg = MIMEText(f"Your OTP is: {otp}")
        # msg['Subject'] = 'Resume Changer - Verify Your Email'
        # msg['From'] = 'noreply@resumechanger.com'
        # msg['To'] = email
        # 
        # with smtplib.SMTP('smtp.gmail.com', 587) as server:
        #     server.starttls()
        #     server.login('your_email@gmail.com', 'your_password')
        #     server.send_message(msg)
        
        return True
