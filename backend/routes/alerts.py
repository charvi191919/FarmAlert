from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from extensions import db
from models.alert import Alert
from models.user import User
from datetime import datetime, date

alerts_bp = Blueprint('alerts', __name__)

@alerts_bp.route('/', methods=['GET'])
@jwt_required()
def get_alerts():
    user_id = int(get_jwt_identity())
    status = request.args.get('status', 'all')

    query = Alert.query.filter_by(user_id=user_id)

    if status != 'all':
        query = query.filter_by(status=status)

    alerts = query.order_by(Alert.created_at.desc()).all()

    return jsonify({
        'alerts': [alert.to_dict() for alert in alerts],
        'count': len(alerts)
    }), 200

@alerts_bp.route('/', methods=['POST'])
@jwt_required()
def create_alert():
    user_id = int(get_jwt_identity())
    data = request.get_json()

    # Validation
    required_fields = ['crop_name', 'mandi_name', 'state', 'target_price', 'deadline_date']
    for field in required_fields:
        if not data.get(field):
            return jsonify({'error': f'{field} is required'}), 400

    # Validate deadline
    try:
        deadline = datetime.strptime(data['deadline_date'], '%Y-%m-%d').date()
        if deadline < date.today():
            return jsonify({'error': 'Deadline must be in the future'}), 400
    except ValueError:
        return jsonify({'error': 'Invalid date format. Use YYYY-MM-DD'}), 400

    alert = Alert(
        user_id=user_id,
        crop_name=data['crop_name'].strip().title(),
        mandi_name=data['mandi_name'].strip().title(),
        state=data['state'].strip().title(),
        target_price=float(data['target_price']),
        deadline_date=deadline,
        notification_method=data.get('notification_method', 'sms')
    )

    db.session.add(alert)
    db.session.commit()

    return jsonify({
        'message': 'Alert created successfully',
        'alert': alert.to_dict()
    }), 201

@alerts_bp.route('/<int:alert_id>', methods=['GET'])
@jwt_required()
def get_alert(alert_id):
    user_id = int(get_jwt_identity())
    alert = Alert.query.filter_by(id=alert_id, user_id=user_id).first()

    if not alert:
        return jsonify({'error': 'Alert not found'}), 404

    return jsonify({'alert': alert.to_dict()}), 200

@alerts_bp.route('/<int:alert_id>', methods=['PUT'])
@jwt_required()
def update_alert(alert_id):
    user_id = int(get_jwt_identity())
    alert = Alert.query.filter_by(id=alert_id, user_id=user_id).first()

    if not alert:
        return jsonify({'error': 'Alert not found'}), 404

    if alert.status not in ['active', 'paused']:
        return jsonify({'error': 'Cannot update triggered or expired alerts'}), 400

    data = request.get_json()

    if 'target_price' in data:
        alert.target_price = float(data['target_price'])
    if 'deadline_date' in data:
        try:
            deadline = datetime.strptime(data['deadline_date'], '%Y-%m-%d').date()
            if deadline < date.today():
                return jsonify({'error': 'Deadline must be in the future'}), 400
            alert.deadline_date = deadline
        except ValueError:
            return jsonify({'error': 'Invalid date format'}), 400
    if 'notification_method' in data:
        alert.notification_method = data['notification_method']
    if 'status' in data and data['status'] in ['active', 'paused']:
        alert.status = data['status']

    db.session.commit()

    return jsonify({
        'message': 'Alert updated successfully',
        'alert': alert.to_dict()
    }), 200

@alerts_bp.route('/<int:alert_id>', methods=['DELETE'])
@jwt_required()
def delete_alert(alert_id):
    user_id = int(get_jwt_identity())
    alert = Alert.query.filter_by(id=alert_id, user_id=user_id).first()

    if not alert:
        return jsonify({'error': 'Alert not found'}), 404

    db.session.delete(alert)
    db.session.commit()

    return jsonify({'message': 'Alert deleted successfully'}), 200

@alerts_bp.route('/<int:alert_id>/pause', methods=['POST'])
@jwt_required()
def pause_alert(alert_id):
    user_id = int(get_jwt_identity())
    alert = Alert.query.filter_by(id=alert_id, user_id=user_id).first()

    if not alert:
        return jsonify({'error': 'Alert not found'}), 404

    if alert.status != 'active':
        return jsonify({'error': 'Only active alerts can be paused'}), 400

    alert.status = 'paused'
    db.session.commit()

    return jsonify({
        'message': 'Alert paused successfully',
        'alert': alert.to_dict()
    }), 200

@alerts_bp.route('/<int:alert_id>/resume', methods=['POST'])
@jwt_required()
def resume_alert(alert_id):
    user_id = int(get_jwt_identity())
    alert = Alert.query.filter_by(id=alert_id, user_id=user_id).first()

    if not alert:
        return jsonify({'error': 'Alert not found'}), 404

    if alert.status != 'paused':
        return jsonify({'error': 'Only paused alerts can be resumed'}), 400

    # Check if deadline has passed
    if alert.deadline_date < date.today():
        return jsonify({'error': 'Cannot resume - deadline has passed'}), 400

    alert.status = 'active'
    db.session.commit()

    return jsonify({
        'message': 'Alert resumed successfully',
        'alert': alert.to_dict()
    }), 200

@alerts_bp.route('/stats', methods=['GET'])
@jwt_required()
def get_alert_stats():
    user_id = int(get_jwt_identity())

    total = Alert.query.filter_by(user_id=user_id).count()
    active = Alert.query.filter_by(user_id=user_id, status='active').count()
    triggered = Alert.query.filter_by(user_id=user_id, status='triggered').count()
    expired = Alert.query.filter_by(user_id=user_id, status='expired').count()
    paused = Alert.query.filter_by(user_id=user_id, status='paused').count()

    return jsonify({
        'total': total,
        'active': active,
        'triggered': triggered,
        'expired': expired,
        'paused': paused
    }), 200
