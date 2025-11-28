"""
Email Configuration for OTP Sending
Supports multiple email providers: Gmail, Outlook, SendGrid
"""
import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Optional

class EmailConfig:
    """Email configuration and sending"""
    
    # Email provider settings
    PROVIDERS = {
        'gmail': {
            'smtp_server': 'smtp.gmail.com',
            'smtp_port': 587,
        },
        'outlook': {
            'smtp_server': 'smtp-mail.outlook.com',
            'smtp_port': 587,
        },
        'yahoo': {
            'smtp_server': 'smtp.mail.yahoo.com',
            'smtp_port': 587,
        }
    }
    
    def __init__(self):
        # Load from environment variables
        self.email_provider = os.getenv('EMAIL_PROVIDER', 'gmail')
        self.smtp_email = os.getenv('SMTP_EMAIL', '')
        self.smtp_password = os.getenv('SMTP_PASSWORD', '')
        self.from_name = os.getenv('FROM_NAME', 'Resume Changer')
        
        # Get provider config
        provider_config = self.PROVIDERS.get(self.email_provider, self.PROVIDERS['gmail'])
        self.smtp_server = os.getenv('SMTP_SERVER', provider_config['smtp_server'])
        self.smtp_port = int(os.getenv('SMTP_PORT', provider_config['smtp_port']))
        
    def is_configured(self) -> bool:
        """Check if email is properly configured"""
        return bool(self.smtp_email and self.smtp_password)
    
    def send_otp_email(self, to_email: str, otp: str) -> tuple[bool, str]:
        """
        Send OTP email to user
        
        Returns:
            (success: bool, message: str)
        """
        if not self.is_configured():
            return False, "Email not configured. Set SMTP_EMAIL and SMTP_PASSWORD environment variables."
        
        try:
            # Create message
            msg = MIMEMultipart('alternative')
            msg['Subject'] = f'Your Resume Changer Verification Code: {otp}'
            msg['From'] = f'{self.from_name} <{self.smtp_email}>'
            msg['To'] = to_email
            
            # Email body (HTML)
            html_body = f"""
            <html>
                <head>
                    <style>
                        body {{
                            font-family: Arial, sans-serif;
                            background-color: #f4f4f4;
                            padding: 20px;
                        }}
                        .container {{
                            max-width: 600px;
                            margin: 0 auto;
                            background: white;
                            padding: 30px;
                            border-radius: 10px;
                            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
                        }}
                        .header {{
                            text-align: center;
                            color: #667eea;
                            font-size: 24px;
                            margin-bottom: 20px;
                        }}
                        .otp-code {{
                            text-align: center;
                            font-size: 36px;
                            font-weight: bold;
                            color: #667eea;
                            background: #f0f4ff;
                            padding: 20px;
                            border-radius: 10px;
                            margin: 20px 0;
                            letter-spacing: 5px;
                        }}
                        .info {{
                            color: #666;
                            font-size: 14px;
                            text-align: center;
                            margin-top: 20px;
                        }}
                        .footer {{
                            text-align: center;
                            color: #999;
                            font-size: 12px;
                            margin-top: 30px;
                            border-top: 1px solid #eee;
                            padding-top: 20px;
                        }}
                    </style>
                </head>
                <body>
                    <div class="container">
                        <div class="header">
                            📄 Resume Changer - Email Verification
                        </div>
                        <p>Hello,</p>
                        <p>Thank you for registering with Resume Changer! Please use the following code to verify your email address:</p>
                        
                        <div class="otp-code">{otp}</div>
                        
                        <div class="info">
                            This code will expire in 10 minutes.<br>
                            If you didn't request this code, please ignore this email.
                        </div>
                        
                        <div class="footer">
                            <p>This is an automated email. Please do not reply.</p>
                            <p>&copy; 2024 Resume Changer. All rights reserved.</p>
                        </div>
                    </div>
                </body>
            </html>
            """
            
            # Plain text fallback
            text_body = f"""
            Resume Changer - Email Verification
            
            Your verification code is: {otp}
            
            This code will expire in 10 minutes.
            If you didn't request this code, please ignore this email.
            
            ---
            This is an automated email. Please do not reply.
            """
            
            # Attach both versions
            part1 = MIMEText(text_body, 'plain')
            part2 = MIMEText(html_body, 'html')
            msg.attach(part1)
            msg.attach(part2)
            
            # Send email
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls()
                server.login(self.smtp_email, self.smtp_password)
                server.send_message(msg)
            
            return True, f"OTP sent successfully to {to_email}"
            
        except smtplib.SMTPAuthenticationError:
            return False, "Email authentication failed. Please check your SMTP credentials."
        except smtplib.SMTPException as e:
            return False, f"Failed to send email: {str(e)}"
        except Exception as e:
            return False, f"Unexpected error: {str(e)}"


# Global email config instance
email_config = EmailConfig()
