from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required
from app import db
from models.price_cache import PriceCache
from services.agmarknet_service import AgmarknetService
from datetime import datetime, date, timedelta

prices_bp = Blueprint('prices', __name__)

# Sample data for demo purposes (since actual Agmarknet API requires registration)
SAMPLE_CROPS = [
    'Wheat', 'Rice', 'Tomato', 'Onion', 'Potato', 'Gram', 'Moong', 'Masoor',
    'Mustard', 'Soybean', 'Cotton', 'Sugarcane', 'Maize', 'Bajra', 'Jowar',
    'Groundnut', 'Turmeric', 'Chilli', 'Garlic', 'Cauliflower', 'Brinjal',
    'Lady Finger', 'Carrot', 'Peas', 'Cabbage', 'Spinach', 'Banana', 'Mango',
    'Apple', 'Orange', 'Pomegranate', 'Grapes', 'Watermelon'
]

SAMPLE_STATES = [
    'Maharashtra', 'Karnataka', 'Punjab', 'Haryana', 'Uttar Pradesh',
    'Madhya Pradesh', 'Rajasthan', 'Gujarat', 'Andhra Pradesh', 'Telangana',
    'Tamil Nadu', 'Bihar', 'West Bengal', 'Odisha', 'Chhattisgarh'
]

SAMPLE_MANDIS = {
    'Maharashtra': ['Pune', 'Mumbai', 'Nashik', 'Nagpur', 'Aurangabad'],
    'Karnataka': ['Bangalore', 'Mysore', 'Hubli', 'Mangalore', 'Belgaum'],
    'Punjab': ['Ludhiana', 'Amritsar', 'Jalandhar', 'Patiala', 'Bathinda'],
    'Haryana': ['Karnal', 'Hisar', 'Rohtak', 'Gurgaon', 'Panipat'],
    'Uttar Pradesh': ['Agra', 'Lucknow', 'Kanpur', 'Varanasi', 'Meerut'],
    'Madhya Pradesh': ['Indore', 'Bhopal', 'Gwalior', 'Jabalpur', 'Ujjain'],
    'Rajasthan': ['Jaipur', 'Jodhpur', 'Kota', 'Udaipur', 'Ajmer'],
    'Gujarat': ['Ahmedabad', 'Surat', 'Vadodara', 'Rajkot', 'Bhavnagar'],
    'Andhra Pradesh': ['Vijayawada', 'Visakhapatnam', 'Guntur', 'Tirupati'],
    'Telangana': ['Hyderabad', 'Warangal', 'Nizamabad', 'Karimnagar'],
    'Tamil Nadu': ['Chennai', 'Coimbatore', 'Madurai', 'Salem', 'Trichy'],
    'Bihar': ['Patna', 'Gaya', 'Muzaffarpur', 'Bhagalpur'],
    'West Bengal': ['Kolkata', 'Howrah', 'Durgapur', 'Siliguri'],
    'Odisha': ['Bhubaneswar', 'Cuttack', 'Rourkela', 'Berhampur'],
    'Chhattisgarh': ['Raipur', 'Bhilai', 'Bilaspur', 'Korba']
}

@prices_bp.route('/crops', methods=['GET'])
def get_crops():
    return jsonify({'crops': sorted(SAMPLE_CROPS)}), 200

@prices_bp.route('/states', methods=['GET'])
def get_states():
    return jsonify({'states': sorted(SAMPLE_STATES)}), 200

@prices_bp.route('/mandis', methods=['GET'])
def get_mandis():
    state = request.args.get('state', '')
    if state and state in SAMPLE_MANDIS:
        return jsonify({'mandis': SAMPLE_MANDIS[state]}), 200
    return jsonify({'mandis': []}), 200

@prices_bp.route('/current', methods=['GET'])
def get_current_prices():
    crop = request.args.get('crop', '')
    state = request.args.get('state', '')
    mandi = request.args.get('mandi', '')

    # Try to get from cache first
    query = PriceCache.query

    if crop:
        query = query.filter(PriceCache.crop_name.ilike(f'%{crop}%'))
    if state:
        query = query.filter(PriceCache.state.ilike(f'%{state}%'))
    if mandi:
        query = query.filter(PriceCache.mandi_name.ilike(f'%{mandi}%'))

    # Get latest prices (last 7 days)
    week_ago = date.today() - timedelta(days=7)
    query = query.filter(PriceCache.price_date >= week_ago)
    query = query.order_by(PriceCache.price_date.desc())

    prices = query.limit(50).all()

    if prices:
        return jsonify({
            'prices': [p.to_dict() for p in prices],
            'source': 'cache'
        }), 200

    # Generate demo data if no cache
    demo_prices = generate_demo_prices(crop, state, mandi)

    return jsonify({
        'prices': demo_prices,
        'source': 'demo',
        'note': 'These are simulated prices for demonstration. Connect to Agmarknet API for real data.'
    }), 200

@prices_bp.route('/trends', methods=['GET'])
def get_price_trends():
    crop = request.args.get('crop', '')
    mandi = request.args.get('mandi', '')
    days = int(request.args.get('days', 30))

    if not crop or not mandi:
        return jsonify({'error': 'Crop and mandi are required'}), 400

    # Generate trend data
    trends = generate_trend_data(crop, mandi, days)

    return jsonify({
        'crop': crop,
        'mandi': mandi,
        'days': days,
        'trends': trends,
        'average': sum(t['modal_price'] for t in trends) / len(trends) if trends else 0,
        'highest': max(t['modal_price'] for t in trends) if trends else 0,
        'lowest': min(t['modal_price'] for t in trends) if trends else 0
    }), 200

def generate_demo_prices(crop, state, mandi):
    import random
    prices = []

    target_crops = [crop] if crop else random.sample(SAMPLE_CROPS, 5)
    target_states = [state] if state else random.sample(SAMPLE_STATES, 3)

    for c in target_crops:
        for s in target_states:
            mandis = [mandi] if mandi else SAMPLE_MANDIS.get(s, ['Main Market'])[:2]
            for m in mandis:
                base_price = random.randint(800, 5000)
                prices.append({
                    'crop_name': c,
                    'state': s,
                    'mandi_name': m,
                    'min_price': base_price - random.randint(50, 200),
                    'max_price': base_price + random.randint(100, 300),
                    'modal_price': base_price,
                    'arrival_quantity': random.randint(100, 5000),
                    'price_date': date.today().isoformat(),
                    'fetched_at': datetime.now().isoformat()
                })

    return prices

def generate_trend_data(crop, mandi, days):
    import random
    trends = []
    base_price = random.randint(1000, 4000)

    for i in range(days):
        price_date = date.today() - timedelta(days=i)
        variation = random.randint(-100, 100)
        modal = base_price + variation + (i * random.randint(-5, 5))

        trends.append({
            'date': price_date.isoformat(),
            'min_price': modal - random.randint(50, 150),
            'max_price': modal + random.randint(100, 250),
            'modal_price': max(100, modal),
            'arrival_quantity': random.randint(200, 3000)
        })

    return list(reversed(trends))
