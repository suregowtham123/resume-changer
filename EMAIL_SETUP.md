# Email Setup Guide for OTP Authentication

## Overview
The Resume Changer application now sends **real OTP codes via email** for user registration verification. This guide will help you configure email sending.

## Quick Setup Options

### Option 1: Gmail (Recommended for Testing)

1. **Enable 2-Factor Authentication** on your Google Account:
   - Go to https://myaccount.google.com/security
   - Enable "2-Step Verification"

2. **Generate App Password**:
   - Go to https://myaccount.google.com/apppasswords
   - Select "Mail" and your device
   - Copy the 16-character password

3. **Configure Environment Variables**:
   ```bash
   cd /home/suregowtham/Documents/demo/resume-changer
   cp .env.example .env
   ```

4. **Edit .env file**:
   ```env
   EMAIL_PROVIDER=gmail
   SMTP_EMAIL=your-email@gmail.com
   SMTP_PASSWORD=your-16-char-app-password
   FROM_NAME=Resume Changer
   ```

### Option 2: Outlook/Hotmail

1. **Configure .env file**:
   ```env
   EMAIL_PROVIDER=outlook
   SMTP_EMAIL=your-email@outlook.com
   SMTP_PASSWORD=your-microsoft-password
   FROM_NAME=Resume Changer
   ```

### Option 3: Custom SMTP Server

```env
EMAIL_PROVIDER=custom
SMTP_EMAIL=noreply@yourdomain.com
SMTP_PASSWORD=your-password
SMTP_SERVER=smtp.yourdomain.com
SMTP_PORT=587
FROM_NAME=Resume Changer
```

## Testing Without Email (Demo Mode)

If you don't configure email, the application will **still work** in demo mode:
- OTP will be shown in the API response
- You can copy it from the browser console or response
- Perfect for local development and testing

## Deployment Options

### Local Development
```bash
# Set environment variables inline
export SMTP_EMAIL=your-email@gmail.com
export SMTP_PASSWORD=your-app-password

# Or use .env file (application will auto-load it if you add python-dotenv)
python3 main.py
```

### Production Deployment

**Important Security Notes:**
- Never commit .env file to git
- Use environment variables in production
- Consider using dedicated email services like:
  - SendGrid (free tier: 100 emails/day)
  - AWS SES (very cheap)
  - Mailgun (free tier: 5000 emails/month)

## Troubleshooting

### "Email authentication failed"
- Gmail: Make sure you're using App Password, not regular password
- Check if 2FA is enabled (required for Gmail App Passwords)
- Verify email and password are correct

### "Connection timed out"
- Check firewall settings
- Verify SMTP port (usually 587 for TLS)
- Some networks block SMTP ports

### "Email not sent" but app works
- This is normal - app falls back to demo mode
- OTP will be shown in API response
- Check browser console for the OTP code

## Email Template

The OTP email includes:
- Beautiful HTML design matching the app
- 6-digit OTP code prominently displayed
- 10-minute expiry notice
- Professional formatting

## Next Steps

After configuring email:
1. Restart the application
2. Register a new user with your real email
3. Check your inbox for OTP email
4. Verify the OTP
5. Login and use the app!

## Support

For issues or questions, check the console logs for detailed error messages.
