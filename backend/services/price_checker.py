from app import db
from models.alert import Alert
from models.price_cache import PriceCache
from models.user import User
from services.notification_service import NotificationService
from services.agmarknet_service import AgmarknetService
from datetime import datetime, date, timedelta
import random

notification_service = NotificationService()

def check_all_alerts():
    """
    Daily scheduled job to check all active alerts against current prices.
    Runs every morning at 6:00 AM.
    """
    print(f"[{datetime.now()}] Starting daily price check...")

    active_alerts = Alert.query.filter_by(status='active').all()

    for alert in active_alerts:
        try:
            check_single_alert(alert)
        except Exception as e:
            print(f"Error checking alert {alert.id}: {e}")
            db.session.rollback()

    # Check for expired alerts
    check_expired_alerts()

    print(f"[{datetime.now()}] Daily price check completed.")

def check_single_alert(alert):
    """Check a single alert against current market prices"""

    # Get latest price for this crop/mandi
    latest_price = PriceCache.query.filter(
        PriceCache.crop_name.ilike(f'%{alert.crop_name}%'),
        PriceCache.mandi_name.ilike(f'%{alert.mandi_name}%')
    ).order_by(PriceCache.price_date.desc()).first()

    # If no cached price, try to fetch or use simulated
    if not latest_price:
        # Try Agmarknet API
        prices = AgmarknetService.fetch_prices(
            commodity=alert.crop_name,
            state=alert.state,
            market=alert.mandi_name
        )

        if prices:
            latest_price = prices[0]
        else:
            # Simulate price for demo
            latest_price = simulate_price(alert)

    current_modal = latest_price.modal_price

    # Update highest price seen
    if current_modal > alert.highest_price_seen:
        alert.highest_price_seen = current_modal

    # Check if target reached
    if current_modal >= alert.target_price:
        alert.status = 'triggered'
        alert.triggered_at = datetime.utcnow()
        db.session.commit()

        notification_service.send_target_reached_alert(alert, current_modal)
        print(f"Alert {alert.id} triggered! Target: {alert.target_price}, Current: {current_modal}")
        return

    # Check for sell warning (price dropping significantly)
    if alert.highest_price_seen > 0:
        drop_percent = ((alert.highest_price_seen - current_modal) / alert.highest_price_seen) * 100
        if drop_percent > 10:  # 10% drop from highest
            notification_service.send_sell_warning(
                alert, current_modal, f"Down {drop_percent:.1f}% from peak"
            )

    db.session.commit()

def check_expired_alerts():
    """Check alerts that have passed their deadline"""
    expired = Alert.query.filter(
        Alert.status == 'active',
        Alert.deadline_date < date.today()
    ).all()

    for alert in expired:
        alert.status = 'expired'
        alert.expired_at = datetime.utcnow()
        alert.nearest_miss_price = alert.highest_price_seen

        # Calculate 30-day average
        thirty_days_ago = date.today() - timedelta(days=30)
        prices = PriceCache.query.filter(
            PriceCache.crop_name.ilike(f'%{alert.crop_name}%'),
            PriceCache.mandi_name.ilike(f'%{alert.mandi_name}%'),
            PriceCache.price_date >= thirty_days_ago
        ).all()

        if prices:
            avg_price = sum(p.modal_price for p in prices) / len(prices)

            # Determine trend
            if len(prices) >= 2:
                recent = prices[0].modal_price
                older = prices[-1].modal_price
                if recent > older:
                    trend = "Rising 📈"
                elif recent < older:
                    trend = "Falling 📉"
                else:
                    trend = "Stable ➡️"
            else:
                trend = "Insufficient data"
        else:
            avg_price = alert.target_price * 0.9
            trend = "No data available"

        db.session.commit()

        notification_service.send_expired_alert(
            alert, alert.highest_price_seen, avg_price, trend
        )

        print(f"Alert {alert.id} expired. Nearest miss: {alert.highest_price_seen}")

def simulate_price(alert):
    """Generate a simulated price for demo purposes"""
    import random

    base = random.randint(1000, 4000)
    price = PriceCache(
        crop_name=alert.crop_name,
        mandi_name=alert.mandi_name,
        state=alert.state,
        min_price=base - random.randint(50, 200),
        max_price=base + random.randint(100, 300),
        modal_price=base,
        arrival_quantity=random.randint(100, 2000),
        price_date=date.today()
    )

    db.session.add(price)
    db.session.commit()

    return price
