from extensions import db
from datetime import datetime

class NotificationLog(db.Model):
    __tablename__ = 'notification_logs'

    id = db.Column(db.Integer, primary_key=True)
    alert_id = db.Column(db.Integer, db.ForeignKey('alerts.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    notification_type = db.Column(db.String(20), nullable=False)  # target_reached, expired, nearest_miss
    channel = db.Column(db.String(20), nullable=False)  # sms, email
    status = db.Column(db.String(20), default='sent')  # sent, failed, pending
    message_content = db.Column(db.Text, nullable=False)
    sent_at = db.Column(db.DateTime, default=datetime.utcnow)
    error_message = db.Column(db.Text, nullable=True)

    def to_dict(self):
        return {
            'id': self.id,
            'alert_id': self.alert_id,
            'notification_type': self.notification_type,
            'channel': self.channel,
            'status': self.status,
            'sent_at': self.sent_at.isoformat()
        }
