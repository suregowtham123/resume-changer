# 🚀 Local Deployment Guide - Resume Changer with OTP Authentication

## ✅ Current Status

**Server Status:** ✅ RUNNING  
**URL:** http://localhost:8000  
**PID:** Check with `cat server.pid`

## 🎯 What's Implemented

### Complete OTP Authentication Flow:
1. **Registration Page** → User enters email & password
2. **OTP Generation** → 6-digit code generated
3. **Email Sending** → OTP sent to user's email (if configured)
4. **OTP Verification Page** → User enters OTP from email
5. **Login Page** → User can login after verification
6. **Dashboard** → Access to resume optimization features

### Features:
- ✅ User registration with email validation
- ✅ OTP generation (6-digit code, 10-minute expiry)
- ✅ Email sending support (Gmail, Outlook, custom SMTP)
- ✅ Demo mode (shows OTP in response if email not configured)
- ✅ OTP verification with expiry check
- ✅ Secure login (only for verified users)
- ✅ Session management
- ✅ Beautiful HTML email templates
- ✅ Resume processing with AI
- ✅ 17+ language support
- ✅ Multiple resume templates

## 🚀 Quick Start

### 1. Server is Already Running!

Check server status:
```bash
cd /home/suregowtham/Documents/demo/resume-changer
cat server.pid
ps aux | grep uvicorn | grep -v grep
```

View logs:
```bash
tail -f server.log
```

### 2. Access the Application

Open your browser and go to:
```
http://localhost:8000
```

You should see the **Registration Page** first.

### 3. Test the Flow (Demo Mode - No Email Configuration)

**Step 1: Register**
- Navigate to http://localhost:8000
- Fill in email: `your-email@example.com`
- Fill in password (min 6 characters)
- Click "Create Account"

**Step 2: Get OTP**
- Check the browser console (F12 → Console tab)
- Or look at the success message on screen
- Copy the 6-digit OTP code (e.g., "636929")

**Step 3: Verify OTP**
- Enter the OTP code in the verification page
- Click "Verify & Continue"

**Step 4: Login**
- Enter your email and password
- Click "Login"

**Step 5: Use the App**
- Upload your resume (PDF/Word/Image)
- Enter target role and skills
- Select language conversion (optional)
- Click "Transform My Resume"

## 📧 Configure Real Email Sending

### Option 1: Gmail (Recommended)

1. **Get App Password:**
   - Visit: https://myaccount.google.com/apppasswords
   - Enable 2FA first if not enabled
   - Generate app password for "Mail"

2. **Create .env file:**
```bash
cd /home/suregowtham/Documents/demo/resume-changer
cat > .env << 'EOF'
EMAIL_PROVIDER=gmail
SMTP_EMAIL=your-email@gmail.com
SMTP_PASSWORD=your-16-char-app-password
FROM_NAME=Resume Changer
EOF
```

3. **Install python-dotenv (optional):**
```bash
/home/suregowtham/Documents/demo/resume-changer/venv/bin/pip install python-dotenv
```

4. **Set environment variables and restart:**
```bash
export SMTP_EMAIL=your-email@gmail.com
export SMTP_PASSWORD=your-app-password
pkill -f uvicorn
nohup /home/suregowtham/Documents/demo/resume-changer/venv/bin/python -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload > server.log 2>&1 &
```

### Option 2: Direct Environment Variables

```bash
cd /home/suregowtham/Documents/demo/resume-changer
pkill -f uvicorn

# Start with email config
SMTP_EMAIL=your-email@gmail.com \
SMTP_PASSWORD=your-app-password \
EMAIL_PROVIDER=gmail \
/home/suregowtham/Documents/demo/resume-changer/venv/bin/python -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload > server.log 2>&1 &
```

## 🔧 Server Management

### Start Server:
```bash
cd /home/suregowtham/Documents/demo/resume-changer
/home/suregowtham/Documents/demo/resume-changer/venv/bin/python -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload > server.log 2>&1 &
echo $! > server.pid
```

### Stop Server:
```bash
cd /home/suregowtham/Documents/demo/resume-changer
kill $(cat server.pid) || pkill -f uvicorn
```

### Restart Server:
```bash
cd /home/suregowtham/Documents/demo/resume-changer
pkill -f uvicorn
sleep 2
/home/suregowtham/Documents/demo/resume-changer/venv/bin/python -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload > server.log 2>&1 &
echo $! > server.pid
```

### View Logs:
```bash
# Real-time logs
tail -f /home/suregowtham/Documents/demo/resume-changer/server.log

# Last 50 lines
tail -50 /home/suregowtham/Documents/demo/resume-changer/server.log
```

## 🧪 Testing with curl

### Test Registration:
```bash
curl -X POST http://localhost:8000/api/register \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","password":"password123"}'
```

### Test OTP Verification:
```bash
curl -X POST http://localhost:8000/api/verify-otp \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","otp":"636929"}'
```

### Test Login:
```bash
curl -X POST http://localhost:8000/api/login \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","password":"password123"}'
```

### Test Resend OTP:
```bash
curl -X POST http://localhost:8000/api/resend-otp \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com"}'
```

## 📊 Data Storage

User data is stored in:
```
/home/suregowtham/Documents/demo/resume-changer/users.json
```

View registered users:
```bash
cat /home/suregowtham/Documents/demo/resume-changer/users.json | python3 -m json.tool
```

## 🔐 Security Features

- ✅ Password hashing (SHA256)
- ✅ OTP expiry (10 minutes)
- ✅ Email verification required before login
- ✅ Session token generation
- ✅ No plain text password storage

## 🌐 Access from Other Devices

If you want to access from other devices on your network:

1. **Find your IP:**
```bash
hostname -I | awk '{print $1}'
```

2. **Access from other devices:**
```
http://YOUR_IP:8000
```

Example: `http://192.168.1.100:8000`

## 📝 File Structure

```
resume-changer/
├── main.py                 # FastAPI server
├── auth_manager.py         # Authentication logic
├── email_config.py         # Email sending (NEW)
├── static/
│   └── dashboard.html     # Complete UI with OTP flow
├── users.json             # User database
├── server.log             # Server logs
├── server.pid             # Server process ID
├── .env.example           # Email config template
└── EMAIL_SETUP.md         # Detailed email setup guide
```

## 🎉 Success Indicators

✅ Server starts without errors  
✅ Can access http://localhost:8000  
✅ Registration page loads  
✅ Can register new user  
✅ OTP is generated (shown in response if email not configured)  
✅ Can verify OTP  
✅ Can login after verification  
✅ Dashboard loads with resume upload  

## ⚠️ Troubleshooting

### "Address already in use"
```bash
pkill -f uvicorn
# Wait 2 seconds
# Start server again
```

### "Email authentication failed"
- Use Gmail App Password, not regular password
- Enable 2FA on Google Account first
- Verify SMTP credentials are correct

### "Cannot access from browser"
- Check if server is running: `ps aux | grep uvicorn`
- Check logs: `tail -f server.log`
- Try http://127.0.0.1:8000 instead of localhost

### "OTP expired"
- OTP expires after 10 minutes
- Click "Resend OTP" to get a new code

## 📞 Support

Check the logs for detailed error messages:
```bash
tail -100 /home/suregowtham/Documents/demo/resume-changer/server.log
```

## 🎯 Next Steps

1. ✅ Server is running
2. ✅ Test registration flow
3. ⏳ Configure email (optional, for real OTP sending)
4. ✅ Upload and process resumes
5. 🎉 Enjoy your AI-powered resume optimizer!

---

**Current Server:** http://localhost:8000  
**Status:** ✅ LIVE and READY  
**Mode:** Demo (OTP shown in response) / Production (after email config)
