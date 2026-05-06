from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from extensions import db
from models.notification_log import NotificationLog
from models.user import User

notifications_bp = Blueprint('notifications', __name__)

@notifications_bp.route('/history', methods=['GET'])
@jwt_required()
def get_notification_history():
    user_id = int(get_jwt_identity())
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)

    logs = NotificationLog.query.filter_by(user_id=user_id)        .order_by(NotificationLog.sent_at.desc())        .paginate(page=page, per_page=per_page, error_out=False)

    return jsonify({
        'notifications': [log.to_dict() for log in logs.items],
        'total': logs.total,
        'pages': logs.pages,
        'current_page': page
    }), 200

@notifications_bp.route('/test', methods=['POST'])
@jwt_required()
def test_notification():
    user_id = int(get_jwt_identity())
    user = User.query.get(user_id)

    if not user:
        return jsonify({'error': 'User not found'}), 404

    data = request.get_json()
    channel = data.get('channel', 'sms')

    # This is a test endpoint - in production, integrate with Twilio/EmailJS
    return jsonify({
        'message': f'Test notification sent via {channel}',
        'to': user.phone if channel == 'sms' else user.email,
        'status': 'simulated_success'
    }), 200
