# FarmAlert API Keys Setup Guide

## Required API Keys

### 1. **Agmarknet API** (Agricultural Prices)
**Purpose:** Fetch crop prices from Indian agricultural markets

**Where to get:**
- Website: https://data.gov.in/
- Go to: "Government of India - Open Data Platform"
- Search for "Agmarknet"
- Register for free account
- API Key: Generate from your account dashboard

**Cost:** FREE

**Setup:**
```
AGMARKNET_API_KEY = your_api_key_here
AGMARKNET_BASE_URL = https://api.data.gov.in/resource/9ef84268-d588-465a-a308-a864a43d0070
```

---

### 2. **SMS Notifications** (Choose One Option)

#### Option A: **Fast2SMS** ⭐ RECOMMENDED (India-focused, Free)
**Best for:** Indian users, farm notifications
- Website: https://www.fast2sms.com/
- **Cost:** FREE tier (unlimited SMS for testing, 100+ daily SMS)
- **Pros:** 
  - No phone number verification required initially
  - Instant approval
  - Popular in India
  - Good delivery rate for local numbers
  
**Setup:**
1. Visit https://www.fast2sms.com/
2. Sign up with email (no phone number needed)
3. Verify email
4. Go to Dashboard → API Key section
5. Copy your API key

```
FAST2SMS_API_KEY = your_api_key_here
```

**Modify backend to use Fast2SMS:**
See section "Switch SMS Provider" below

---

#### Option B: **Twilio** (International, Free Trial)
- Website: https://www.twilio.com/
- **Cost:** $0.0075 per SMS (small cost)
- **Requires:** Credit card for trial ($15 free credits)
- **Note:** Requires a trial phone number from Twilio

```
TWILIO_ACCOUNT_SID = your_account_sid
TWILIO_AUTH_TOKEN = your_auth_token
TWILIO_PHONE_NUMBER = +1234567890 (Twilio assigns this)
```

---

#### Option C: **Firebase Cloud Messaging (FCM)** (Free, App-based)
- Website: https://firebase.google.com/
- **Cost:** FREE
- **Pros:** Built-in to Firebase, very reliable
- **Cons:** Requires mobile app setup, not SMS (push notifications instead)

---

### 3. **Email Notifications** (Optional)
**EmailJS** - Send emails for notifications
- Website: https://www.emailjs.com/
- **Cost:** FREE tier (200 emails/month)
- **Setup:**
  1. Register at https://www.emailjs.com/
  2. Go to Account → API
  3. Copy Service ID, Template ID, and User ID

```
EMAILJS_SERVICE_ID = service_xxx
EMAILJS_TEMPLATE_ID = template_xxx
EMAILJS_USER_ID = user_xxx
```

---

### 4. **JWT & Security Keys** (Already Set)
These have defaults but can be customized:

```
SECRET_KEY = farmalert-dev-secret-key-2026
JWT_SECRET_KEY = farmalert-jwt-secret-2026
```

Change these in production to something random:
```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

---

## How to Add API Keys to Your App

### Method 1: Environment Variables (Recommended)
Create a `.env` file in the `backend` folder:

```bash
# backend/.env
AGMARKNET_API_KEY=your_api_key_here
FAST2SMS_API_KEY=your_api_key_here
EMAILJS_SERVICE_ID=service_xxx
EMAILJS_TEMPLATE_ID=template_xxx
EMAILJS_USER_ID=user_xxx
SECRET_KEY=your_random_secret_key
JWT_SECRET_KEY=your_random_jwt_key
```

Then install python-dotenv:
```bash
pip install python-dotenv
```

Update `config.py` to load .env:
```python
from dotenv import load_dotenv
load_dotenv()
```

### Method 2: Set System Environment Variables
**Windows (PowerShell):**
```powershell
$env:AGMARKNET_API_KEY = "your_api_key_here"
$env:FAST2SMS_API_KEY = "your_api_key_here"
```

---

## Quick Setup (Fast2SMS Recommended)

1. **Sign up** → https://www.fast2sms.com/
2. **Verify email** (instant)
3. **Copy API Key** from Dashboard
4. **Add to .env file** in backend folder
5. **Done!** (No phone number needed)

---

## Cost Summary

| Service | Cost | Notes |
|---------|------|-------|
| Agmarknet API | FREE | Indian agricultural data |
| Fast2SMS | FREE | 100+ SMS/day free tier |
| Twilio | $0.0075/SMS | Requires credit card |
| EmailJS | FREE | 200 emails/month |
| Firebase FCM | FREE | App push notifications |

---

## Recommended Setup (Minimum Cost)

✅ **Free & No Credit Card Needed:**
- Agmarknet API (free)
- Fast2SMS (free)
- EmailJS (free tier)
- **Total: $0**

This gives you:
- ✅ Crop prices
- ✅ SMS alerts
- ✅ Email notifications
- ✅ All for FREE

No personal phone number required! 🎉
