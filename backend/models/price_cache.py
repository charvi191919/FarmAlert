from extensions import db
from datetime import datetime

class PriceCache(db.Model):
    __tablename__ = 'price_cache'

    id = db.Column(db.Integer, primary_key=True)
    crop_name = db.Column(db.String(100), nullable=False)
    mandi_name = db.Column(db.String(100), nullable=False)
    state = db.Column(db.String(50), nullable=False)
    min_price = db.Column(db.Float, nullable=False)
    max_price = db.Column(db.Float, nullable=False)
    modal_price = db.Column(db.Float, nullable=False)
    arrival_quantity = db.Column(db.Float, default=0.0)
    price_date = db.Column(db.Date, nullable=False)
    fetched_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'crop_name': self.crop_name,
            'mandi_name': self.mandi_name,
            'state': self.state,
            'min_price': self.min_price,
            'max_price': self.max_price,
            'modal_price': self.modal_price,
            'arrival_quantity': self.arrival_quantity,
            'price_date': self.price_date.isoformat(),
            'fetched_at': self.fetched_at.isoformat()
        }
