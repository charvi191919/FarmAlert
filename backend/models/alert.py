from extensions import db
from datetime import datetime

class Alert(db.Model):
    __tablename__ = 'alerts'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    crop_name = db.Column(db.String(100), nullable=False)
    mandi_name = db.Column(db.String(100), nullable=False)
    state = db.Column(db.String(50), nullable=False)
    target_price = db.Column(db.Float, nullable=False)  # Price per quintal
    deadline_date = db.Column(db.Date, nullable=False)
    status = db.Column(db.String(20), default='active')  # active, triggered, expired, paused
    notification_method = db.Column(db.String(20), default='sms')  # sms, email, both
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    triggered_at = db.Column(db.DateTime, nullable=True)
    expired_at = db.Column(db.DateTime, nullable=True)
    highest_price_seen = db.Column(db.Float, default=0.0)
    nearest_miss_price = db.Column(db.Float, default=0.0)

    def to_dict(self):
        return {
            'id': self.id,
            'crop_name': self.crop_name,
            'mandi_name': self.mandi_name,
            'state': self.state,
            'target_price': self.target_price,
            'deadline_date': self.deadline_date.isoformat(),
            'status': self.status,
            'notification_method': self.notification_method,
            'created_at': self.created_at.isoformat(),
            'triggered_at': self.triggered_at.isoformat() if self.triggered_at else None,
            'highest_price_seen': self.highest_price_seen,
            'nearest_miss_price': self.nearest_miss_price,
            'days_remaining': (self.deadline_date - datetime.now().date()).days if self.status == 'active' else 0
        }
