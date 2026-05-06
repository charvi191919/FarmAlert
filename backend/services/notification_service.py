from twilio.rest import Client
import requests
from extensions import db
from models.notification_log import NotificationLog
from models.user import User
from models.alert import Alert
from config import Config

class NotificationService:
    def __init__(self):
        self.twilio_client = None
        if Config.TWILIO_ACCOUNT_SID and Config.TWILIO_AUTH_TOKEN:
            self.twilio_client = Client(Config.TWILIO_ACCOUNT_SID, Config.TWILIO_AUTH_TOKEN)
        
        # Fast2SMS API
        self.fast2sms_api_key = getattr(Config, 'FAST2SMS_API_KEY', None)

    def send_sms(self, to_phone, message, alert_id=None, user_id=None, notification_type='general'):
        """Send SMS via Fast2SMS (preferred) or Twilio"""
        log = NotificationLog(
            alert_id=alert_id,
            user_id=user_id,
            notification_type=notification_type,
            channel='sms',
            message_content=message
        )

        # Try Fast2SMS first (FREE option)
        if self.fast2sms_api_key:
            return self._send_sms_fast2sms(to_phone, message, log)
        
        # Fallback to Twilio
        if self.twilio_client and Config.TWILIO_PHONE_NUMBER:
            return self._send_sms_twilio(to_phone, message, log)
        
        # No SMS provider configured - simulate
        log.status = 'failed'
        log.error_message = 'No SMS provider configured (Fast2SMS or Twilio)'
        db.session.add(log)
        db.session.commit()
        print(f"[SIMULATED SMS] To: {to_phone}\nMessage: {message}")
        return {'success': False, 'simulated': True, 'message': 'No SMS provider configured - message logged'}

    def _send_sms_fast2sms(self, to_phone, message, log):
        """Send SMS via Fast2SMS API"""
        try:
            headers = {
                'authorization': self.fast2sms_api_key,
                'Content-Type': 'application/json'
            }
            payload = {
                'route': 'q',  # Quality route
                'message': message[:160],  # SMS limit
                'numbers': to_phone.replace('+', '')  # Remove + prefix
            }
            
            response = requests.post(
                'https://www.fast2sms.com/dev/bulkV2',
                headers=headers,
                json=payload,
                timeout=10
            )
            
            if response.status_code == 200:
                result = response.json()
                if result.get('return'):  # return=true means success
                    log.status = 'sent'
                    db.session.add(log)
                    db.session.commit()
                    print(f"✅ Fast2SMS sent to {to_phone}")
                    return {'success': True, 'provider': 'fast2sms'}
            
            log.status = 'failed'
            log.error_message = f"Fast2SMS error: {response.text}"
            db.session.add(log)
            db.session.commit()
            return {'success': False, 'error': response.text}
            
        except Exception as e:
            log.status = 'failed'
            log.error_message = str(e)
            db.session.add(log)
            db.session.commit()
            print(f"❌ Fast2SMS failed: {str(e)}")
            return {'success': False, 'error': str(e)}

    def _send_sms_twilio(self, to_phone, message, log):
        """Send SMS via Twilio"""
        try:
            message_obj = self.twilio_client.messages.create(
                body=message,
                from_=Config.TWILIO_PHONE_NUMBER,
                to=to_phone
            )
            log.status = 'sent'
            db.session.add(log)
            db.session.commit()
            print(f"✅ Twilio sent to {to_phone}")
            return {'success': True, 'sid': message_obj.sid, 'provider': 'twilio'}

        except Exception as e:
            log.status = 'failed'
            log.error_message = str(e)
            db.session.add(log)
            db.session.commit()
            print(f"❌ Twilio failed: {str(e)}")
            return {'success': False, 'error': str(e)}

    def send_email(self, to_email, subject, message, alert_id=None, user_id=None, notification_type='general'):
        """Send email via EmailJS API"""
        # For test emails, if alert_id and user_id are not provided, use dummy values
        if alert_id is None or user_id is None:
            # Use dummy IDs for test emails (-1 indicates test)
            alert_id = alert_id or -1
            user_id = user_id or -1
        
        log = NotificationLog(
            alert_id=alert_id,
            user_id=user_id,
            notification_type=notification_type,
            channel='email',
            message_content=f"Subject: {subject}\n\n{message}"
        )

        # Try to send via EmailJS API
        try:
            return self._send_email_emailjs(to_email, subject, message, log)
        except Exception as e:
            log.status = 'failed'
            log.error_message = str(e)
            db.session.add(log)
            db.session.commit()
            print(f"❌ Email failed: {str(e)}")
            return {'success': False, 'error': str(e)}

    def _send_email_emailjs(self, to_email, subject, message, log):
        """Send email via EmailJS REST API"""
        try:
            # EmailJS REST API endpoint
            emailjs_url = 'https://api.emailjs.com/api/v1.0/email/send'
            
            # Prepare email data for EmailJS
            email_data = {
                'service_id': Config.EMAILJS_SERVICE_ID,
                'template_id': Config.EMAILJS_TEMPLATE_ID,
                'user_id': Config.EMAILJS_USER_ID,
                'template_params': {
                    'to_email': to_email,
                    'subject': subject,
                    'message': message
                }
            }
            
            # Send request to EmailJS
            response = requests.post(
                emailjs_url,
                json=email_data,
                timeout=10,
                headers={'Content-Type': 'application/json'}
            )
            
            # Check if request was successful
            if response.status_code == 200:
                log.status = 'sent'
                db.session.add(log)
                db.session.commit()
                print(f"✅ Email sent via EmailJS to {to_email}")
                return {'success': True, 'provider': 'emailjs'}
            else:
                log.status = 'failed'
                log.error_message = f"EmailJS error: {response.text}"
                db.session.add(log)
                db.session.commit()
                return {'success': False, 'error': response.text}
                
        except Exception as e:
            log.status = 'failed'
            log.error_message = str(e)
            db.session.add(log)
            db.session.commit()
            return {'success': False, 'error': str(e)}

    def send_target_reached_alert(self, alert, current_price):
        """Send notification when target price is reached"""
        user = User.query.get(alert.user_id)
        if not user:
            return

        message = (
            f"🌾 FarmAlert: Target Price Reached!\n\n"
            f"Crop: {alert.crop_name}\n"
            f"Market: {alert.mandi_name}, {alert.state}\n"
            f"Target: ₹{alert.target_price}/quintal\n"
            f"Current: ₹{current_price}/quintal\n\n"
            f"Visit your dashboard to take action."
        )

        results = []
        if alert.notification_method in ['sms', 'both']:
            results.append(self.send_sms(
                user.phone, message, alert.id, user.id, 'target_reached'
            ))

        if alert.notification_method in ['email', 'both'] and user.email:
            results.append(self.send_email(
                user.email,
                f"FarmAlert: {alert.crop_name} Target Price Reached!",
                message,
                alert.id, user.id, 'target_reached'
            ))

        return results

    def send_expired_alert(self, alert, highest_price, avg_price, trend):
        """Send 'Nearest Miss' report when alert expires"""
        user = User.query.get(alert.user_id)
        if not user:
            return

        suggestion = avg_price * 0.95  # Suggest 5% below average

        message = (
            f"📊 FarmAlert: Alert Expired - Nearest Miss Report\n\n"
            f"Crop: {alert.crop_name}\n"
            f"Market: {alert.mandi_name}, {alert.state}\n"
            f"Target: ₹{alert.target_price}/quintal\n"
            f"Highest Price Seen: ₹{highest_price}/quintal\n"
            f"30-Day Average: ₹{avg_price:.0f}/quintal\n\n"
            f"💡 Smart Suggestion: Set next target at ₹{suggestion:.0f}/quintal\n"
            f"📈 Trend: {trend}\n\n"
            f"Create a new alert from your dashboard."
        )

        results = []
        if alert.notification_method in ['sms', 'both']:
            results.append(self.send_sms(
                user.phone, message, alert.id, user.id, 'expired'
            ))

        if alert.notification_method in ['email', 'both'] and user.email:
            results.append(self.send_email(
                user.email,
                f"FarmAlert: {alert.crop_name} Alert Expired",
                message,
                alert.id, user.id, 'expired'
            ))

        return results

    def send_sell_warning(self, alert, current_price, trend):
        """Send warning if prices are trending down"""
        user = User.query.get(alert.user_id)
        if not user:
            return

        message = (
            f"⚠️ FarmAlert: Sell Warning!\n\n"
            f"Crop: {alert.crop_name}\n"
            f"Market: {alert.mandi_name}, {alert.state}\n"
            f"Current Price: ₹{current_price}/quintal\n"
            f"Your Target: ₹{alert.target_price}/quintal\n"
            f"Trend: {trend}\n\n"
            f"Prices are falling! Consider selling now to avoid further losses."
        )

        results = []
        if alert.notification_method in ['sms', 'both']:
            results.append(self.send_sms(
                user.phone, message, alert.id, user.id, 'sell_warning'
            ))

        if alert.notification_method in ['email', 'both'] and user.email:
            results.append(self.send_email(
                user.email,
                f"FarmAlert: Sell Warning for {alert.crop_name}",
                message,
                alert.id, user.id, 'sell_warning'
            ))

        return results
