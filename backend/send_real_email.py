#!/usr/bin/env python3
"""Test script to send a real alert email using EmailJS API"""
import sys
import os
from app import create_app
from services.notification_service import NotificationService
from config import Config

# Create app context
app = create_app()

with app.app_context():
    notification_service = NotificationService()
    
    # Test email address
    test_email = "deepusdd1999@gmail.com"
    
    # Check if EmailJS is configured
    print("=" * 70)
    print("📧 EMAIL SENDING TEST - FarmAlert Target Price Alert")
    print("=" * 70)
    print()
    
    if not Config.EMAILJS_SERVICE_ID or not Config.EMAILJS_TEMPLATE_ID or not Config.EMAILJS_USER_ID:
        print("❌ EmailJS NOT CONFIGURED!")
        print("Please add to your .env file:")
        print("   EMAILJS_SERVICE_ID=service_xxxx")
        print("   EMAILJS_TEMPLATE_ID=template_xxxx")
        print("   EMAILJS_USER_ID=xxxxxxxx")
        sys.exit(1)
    
    print("✅ EmailJS Configured:")
    print(f"   Service ID: {Config.EMAILJS_SERVICE_ID[:20]}...")
    print(f"   Template ID: {Config.EMAILJS_TEMPLATE_ID[:20]}...")
    print(f"   User ID: {Config.EMAILJS_USER_ID[:20]}...")
    print()
    
    # Email template based on user's requirements
    crop_name = "Wheat"
    mandi_name = "APMC Mandi"
    state = "Maharashtra"
    target_price = "2500"
    current_price = "2480"
    farmer_name = "Farmer"
    
    subject = f"🌾 FarmAlert: {crop_name} Target Price Reached!"
    
    message = f"""🌾 Target Price Reached!

Hello {farmer_name},

Great news! Your crop {crop_name} has reached your target price. This may be a good time to consider selling for better profit.

Alert Details
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Crop: {crop_name}
Market: {mandi_name}, {state}
Your Target Price: ₹{target_price} / quintal
Current Market Price: ₹{current_price} / quintal
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

💡 Recommendation: Consider checking the latest market trend and selling now if the price meets your expected profit.

Open FarmAlert Dashboard to view more details and manage your alerts.

This alert was generated because your saved target price was reached.

Best regards,
FarmAlert Team
"""
    
    print(f"📧 Sending email to: {test_email}")
    print(f"📝 Subject: {subject}")
    print()
    print("Message Preview:")
    print("─" * 70)
    print(message)
    print("─" * 70)
    print()
    
    print("🔄 Sending email via EmailJS API...")
    result = notification_service.send_email(
        to_email=test_email,
        subject=subject,
        message=message,
        notification_type='target_reached_test'
    )
    
    print()
    print("=" * 70)
    if result.get('success'):
        print("✅ EMAIL SENT SUCCESSFULLY!")
        print(f"Provider: {result.get('provider', 'unknown')}")
        print(f"Recipient: {test_email}")
    else:
        print("❌ EMAIL FAILED TO SEND")
        print(f"Error: {result.get('error', 'Unknown error')}")
    print("=" * 70)
