import requests
from datetime import datetime, date
from app import db
from models.price_cache import PriceCache
from config import Config
import json

class AgmarknetService:
    BASE_URL = Config.AGMARKNET_BASE_URL
    API_KEY = Config.AGMARKNET_API_KEY

    @staticmethod
    def fetch_prices(commodity=None, state=None, market=None, date_from=None, date_to=None):
        """
        Fetch prices from Agmarknet API.
        Note: This requires a valid API key from data.gov.in
        """
        if not AgmarknetService.API_KEY:
            print("Warning: Agmarknet API key not configured. Using demo data.")
            return None

        params = {
            'api-key': AgmarknetService.API_KEY,
            'format': 'json',
            'limit': 100
        }

        if commodity:
            params['filters[commodity]'] = commodity
        if state:
            params['filters[state]'] = state
        if market:
            params['filters[market]'] = market
        if date_from:
            params['filters[arrival_date]'] = date_from

        try:
            response = requests.get(AgmarknetService.BASE_URL, params=params, timeout=30)
            response.raise_for_status()
            data = response.json()

            records = data.get('records', [])
            prices = []

            for record in records:
                price = PriceCache(
                    crop_name=record.get('commodity', ''),
                    mandi_name=record.get('market', ''),
                    state=record.get('state', ''),
                    min_price=float(record.get('min_price', 0)),
                    max_price=float(record.get('max_price', 0)),
                    modal_price=float(record.get('modal_price', 0)),
                    arrival_quantity=float(record.get('arrival_quantity', 0)),
                    price_date=datetime.strptime(record.get('arrival_date'), '%d %b %Y').date()
                )
                prices.append(price)

            # Save to cache
            for price in prices:
                existing = PriceCache.query.filter_by(
                    crop_name=price.crop_name,
                    mandi_name=price.mandi_name,
                    price_date=price.price_date
                ).first()

                if not existing:
                    db.session.add(price)

            db.session.commit()
            return prices

        except requests.RequestException as e:
            print(f"Error fetching from Agmarknet: {e}")
            return None
        except Exception as e:
            print(f"Error processing Agmarknet data: {e}")
            db.session.rollback()
            return None

    @staticmethod
    def get_cached_prices(crop_name, mandi_name, days=30):
        """Get cached prices for analysis"""
        from datetime import timedelta

        since = date.today() - timedelta(days=days)
        prices = PriceCache.query.filter(
            PriceCache.crop_name.ilike(f'%{crop_name}%'),
            PriceCache.mandi_name.ilike(f'%{mandi_name}%'),
            PriceCache.price_date >= since
        ).order_by(PriceCache.price_date.desc()).all()

        return prices
