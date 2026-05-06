from flask import Blueprint, request, jsonify
from extensions import db
from models.price_cache import PriceCache
from services.agmarknet_service import AgmarknetService
from datetime import date, timedelta

prices_bp = Blueprint('prices', __name__)

# Used only when the live API is unavailable and no cache exists yet.
FALLBACK_CROPS = [
    'Wheat', 'Rice', 'Tomato', 'Onion', 'Potato', 'Gram', 'Moong', 'Masoor',
    'Mustard', 'Soybean', 'Cotton', 'Sugarcane', 'Maize', 'Bajra', 'Jowar',
    'Groundnut', 'Turmeric', 'Chilli', 'Garlic', 'Cauliflower', 'Brinjal',
    'Lady Finger', 'Carrot', 'Peas', 'Cabbage', 'Spinach', 'Banana', 'Mango',
    'Apple', 'Orange', 'Pomegranate', 'Grapes', 'Watermelon'
]

FALLBACK_STATES = [
    'Maharashtra', 'Karnataka', 'Punjab', 'Haryana', 'Uttar Pradesh',
    'Madhya Pradesh', 'Rajasthan', 'Gujarat', 'Andhra Pradesh', 'Telangana',
    'Tamil Nadu', 'Bihar', 'West Bengal', 'Odisha', 'Chhattisgarh'
]

FALLBACK_MANDIS = {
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


def _positive_int(value, default, maximum=10000):
    try:
        parsed = int(value)
    except (TypeError, ValueError):
        return default
    return max(1, min(parsed, maximum))


def _cache_query(crop=None, state=None, mandi=None, days=30):
    query = PriceCache.query

    if crop:
        query = query.filter(PriceCache.crop_name.ilike(f'%{crop}%'))
    if state:
        query = query.filter(PriceCache.state.ilike(f'%{state}%'))
    if mandi:
        query = query.filter(PriceCache.mandi_name.ilike(f'%{mandi}%'))

    since = date.today() - timedelta(days=days)
    return query.filter(PriceCache.price_date >= since)


def _metadata(result):
    return {
        'source': result.get('source'),
        'using_sample_key': result.get('using_sample_key', False),
        'api_updated_at': result.get('api_updated_at'),
        'total': result.get('total', 0),
        'count': result.get('count', 0),
        'limit': result.get('limit'),
        'offset': result.get('offset'),
    }


def _cache_values(column, state=None):
    query = db.session.query(column).distinct()
    if state:
        query = query.filter(PriceCache.state.ilike(state))

    return sorted({value for (value,) in query.all() if value})


@prices_bp.route('/crops', methods=['GET'])
def get_crops():
    result = AgmarknetService.fetch_reference_values('commodity')
    crops = result.get('values', []) if result.get('ok') else []
    source = result.get('source')

    if not crops:
        crops = _cache_values(PriceCache.crop_name)
        source = 'cache' if crops else 'fallback'

    if not crops:
        crops = sorted(FALLBACK_CROPS)

    return jsonify({
        'crops': crops,
        'source': source,
        'using_sample_key': result.get('using_sample_key', False),
        'api_updated_at': result.get('api_updated_at'),
        'note': result.get('error') if not result.get('ok') else None
    }), 200


@prices_bp.route('/states', methods=['GET'])
def get_states():
    result = AgmarknetService.fetch_reference_values('state')
    states = result.get('values', []) if result.get('ok') else []
    source = result.get('source')

    if not states:
        states = _cache_values(PriceCache.state)
        source = 'cache' if states else 'fallback'

    if not states:
        states = sorted(FALLBACK_STATES)

    return jsonify({
        'states': states,
        'source': source,
        'using_sample_key': result.get('using_sample_key', False),
        'api_updated_at': result.get('api_updated_at'),
        'note': result.get('error') if not result.get('ok') else None
    }), 200


@prices_bp.route('/mandis', methods=['GET'])
def get_mandis():
    state = request.args.get('state', '').strip()
    result = AgmarknetService.fetch_reference_values('market', filters={'state': state} if state else {})
    mandis = result.get('values', []) if result.get('ok') else []
    source = result.get('source')

    if not mandis:
        mandis = _cache_values(PriceCache.mandi_name, state=state)
        source = 'cache' if mandis else 'fallback'

    if not mandis and state in FALLBACK_MANDIS:
        mandis = FALLBACK_MANDIS[state]

    return jsonify({
        'mandis': mandis,
        'source': source,
        'using_sample_key': result.get('using_sample_key', False),
        'api_updated_at': result.get('api_updated_at'),
        'note': result.get('error') if not result.get('ok') else None
    }), 200


@prices_bp.route('/current', methods=['GET'])
def get_current_prices():
    crop = request.args.get('crop', '').strip()
    state = request.args.get('state', '').strip()
    mandi = request.args.get('mandi', '').strip()
    limit = _positive_int(request.args.get('limit'), 50, maximum=500)
    try:
        offset = int(request.args.get('offset', 0))
    except (TypeError, ValueError):
        offset = 0

    live_result = AgmarknetService.fetch_live_prices(
        commodity=crop or None,
        state=state or None,
        market=mandi or None,
        limit=limit,
        offset=max(0, min(offset, 100000))
    )

    if live_result.get('ok'):
        return jsonify({
            'prices': [price.to_dict() for price in live_result.get('prices', [])],
            **_metadata(live_result),
            'note': (
                'Using the public sample data.gov.in key, so results are real but limited. '
                'Set AGMARKNET_API_KEY in backend/.env for full results.'
                if live_result.get('using_sample_key') else None
            )
        }), 200

    cached_prices = (
        _cache_query(crop=crop, state=state, mandi=mandi, days=30)
        .order_by(PriceCache.price_date.desc(), PriceCache.fetched_at.desc())
        .limit(limit)
        .all()
    )

    return jsonify({
        'prices': [price.to_dict() for price in cached_prices],
        'source': 'cache' if cached_prices else 'unavailable',
        'count': len(cached_prices),
        'live_error': live_result.get('error'),
        'note': 'Live Agmarknet fetch failed; showing cached data.' if cached_prices else 'Live Agmarknet fetch failed and no cached data was found.'
    }), 200


@prices_bp.route('/trends', methods=['GET'])
def get_price_trends():
    crop = request.args.get('crop', '').strip()
    mandi = request.args.get('mandi', '').strip()
    days = _positive_int(request.args.get('days'), 30, maximum=365)

    if not crop or not mandi:
        return jsonify({'error': 'Crop and mandi are required'}), 400

    prices = (
        _cache_query(crop=crop, mandi=mandi, days=days)
        .order_by(PriceCache.price_date.asc())
        .all()
    )

    trends = [
        {
            'date': price.price_date.isoformat(),
            'min_price': price.min_price,
            'max_price': price.max_price,
            'modal_price': price.modal_price,
            'arrival_quantity': price.arrival_quantity
        }
        for price in prices
    ]

    return jsonify({
        'crop': crop,
        'mandi': mandi,
        'days': days,
        'trends': trends,
        'source': 'cache',
        'average': sum(t['modal_price'] for t in trends) / len(trends) if trends else 0,
        'highest': max(t['modal_price'] for t in trends) if trends else 0,
        'lowest': min(t['modal_price'] for t in trends) if trends else 0,
        'note': None if trends else 'No cached real-price history yet. Search this market over time to build trend data.'
    }), 200
