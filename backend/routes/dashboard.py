from flask import Blueprint, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from extensions import db
from models.alert import Alert
from models.user import User
from models.notification_log import NotificationLog
from sqlalchemy import func
from datetime import datetime, date, timedelta

dashboard_bp = Blueprint('dashboard', __name__)

@dashboard_bp.route('/summary', methods=['GET'])
@jwt_required()
def get_dashboard_summary():
    user_id = int(get_jwt_identity())

    # Alert statistics
    total_alerts = Alert.query.filter_by(user_id=user_id).count()
    active_alerts = Alert.query.filter_by(user_id=user_id, status='active').count()
    triggered_alerts = Alert.query.filter_by(user_id=user_id, status='triggered').count()
    expired_alerts = Alert.query.filter_by(user_id=user_id, status='expired').count()

    # Recent notifications
    recent_notifications = NotificationLog.query.filter_by(user_id=user_id)        .order_by(NotificationLog.sent_at.desc())        .limit(5).all()

    # Alerts expiring soon (within 3 days)
    soon = date.today() + timedelta(days=3)
    expiring_soon = Alert.query.filter(
        Alert.user_id == user_id,
        Alert.status == 'active',
        Alert.deadline_date <= soon
    ).count()

    return jsonify({
        'alert_stats': {
            'total': total_alerts,
            'active': active_alerts,
            'triggered': triggered_alerts,
            'expired': expired_alerts,
            'expiring_soon': expiring_soon
        },
        'recent_notifications': [n.to_dict() for n in recent_notifications],
        'success_rate': round((triggered_alerts / max(total_alerts, 1)) * 100, 1)
    }), 200

@dashboard_bp.route('/activity', methods=['GET'])
@jwt_required()
def get_activity_feed():
    user_id = int(get_jwt_identity())
    days = request.args.get('days', 30, type=int)

    since = date.today() - timedelta(days=days)

    # Get alerts created in period
    alerts_created = Alert.query.filter(
        Alert.user_id == user_id,
        Alert.created_at >= since
    ).order_by(Alert.created_at.desc()).all()

    # Get notifications in period
    notifications = NotificationLog.query.filter(
        NotificationLog.user_id == user_id,
        NotificationLog.sent_at >= since
    ).order_by(NotificationLog.sent_at.desc()).all()

    # Combine into activity feed
    activities = []

    for alert in alerts_created:
        activities.append({
            'type': 'alert_created',
            'date': alert.created_at.isoformat(),
            'message': f"Created alert for {alert.crop_name} at {alert.mandi_name}",
            'details': alert.to_dict()
        })

    for notif in notifications:
        activities.append({
            'type': f'notification_{notif.notification_type}',
            'date': notif.sent_at.isoformat(),
            'message': f"{notif.notification_type.replace('_', ' ').title()} notification sent via {notif.channel}",
            'status': notif.status
        })

    activities.sort(key=lambda x: x['date'], reverse=True)

    return jsonify({
        'activities': activities[:20],
        'period_days': days
    }), 200
