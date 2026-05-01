from twilio.rest import Client
import requests
from app import db
from models.notification_log import NotificationLog
from models.user import User
from models.alert import Alert
from config import Config

class NotificationService:
    def __init__(self):
        self.twilio_client = None
        if Config.TWILIO_ACCOUNT_SID and Config.TWILIO_AUTH_TOKEN:
            self.twilio_client = Client(Config.TWILIO_ACCOUNT_SID, Config.TWILIO_AUTH_TOKEN)

    def send_sms(self, to_phone, message, alert_id=None, user_id=None, notification_type='general'):
        """Send SMS via Twilio"""
        log = NotificationLog(
            alert_id=alert_id,
            user_id=user_id,
            notification_type=notification_type,
            channel='sms',
            message_content=message
        )

        if not self.twilio_client or not Config.TWILIO_PHONE_NUMBER:
            log.status = 'failed'
            log.error_message = 'Twilio not configured'
            db.session.add(log)
            db.session.commit()
            print(f"[SIMULATED SMS] To: {to_phone}\nMessage: {message}")
            return {'success': False, 'simulated': True, 'message': 'Twilio not configured - message logged'}

        try:
            message_obj = self.twilio_client.messages.create(
                body=message,
                from_=Config.TWILIO_PHONE_NUMBER,
                to=to_phone
            )
            log.status = 'sent'
            db.session.add(log)
            db.session.commit()
            return {'success': True, 'sid': message_obj.sid}

        except Exception as e:
            log.status = 'failed'
            log.error_message = str(e)
            db.session.add(log)
            db.session.commit()
            return {'success': False, 'error': str(e)}

    def send_email(self, to_email, subject, message, alert_id=None, user_id=None, notification_type='general'):
        """Send email via EmailJS (server-side simulation)"""
        log = NotificationLog(
            alert_id=alert_id,
            user_id=user_id,
            notification_type=notification_type,
            channel='email',
            message_content=f"Subject: {subject}\n\n{message}"
        )

        # EmailJS is typically client-side, so we simulate here
        # In production, use SMTP or a server-side email service
        log.status = 'sent'
        db.session.add(log)
        db.session.commit()

        print(f"[SIMULATED EMAIL] To: {to_email}\nSubject: {subject}\nMessage: {message}")
        return {'success': True, 'simulated': True, 'message': 'Email logged (configure SMTP for production)'}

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
