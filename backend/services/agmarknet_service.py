import requests
from datetime import datetime, date
from extensions import db
from models.price_cache import PriceCache
from config import Config


class AgmarknetService:
    BASE_URL = Config.AGMARKNET_BASE_URL

    @staticmethod
    def _active_api_key():
        return (Config.AGMARKNET_API_KEY or Config.AGMARKNET_SAMPLE_API_KEY or '').strip()

    @staticmethod
    def _using_sample_key():
        return not bool((Config.AGMARKNET_API_KEY or '').strip())

    @staticmethod
    def _to_float(value, default=0.0):
        if value in (None, ''):
            return default
        try:
            return float(str(value).replace(',', '').strip())
        except (TypeError, ValueError):
            return default

    @staticmethod
    def _parse_price_date(value):
        if not value:
            return date.today()

        for fmt in ('%d/%m/%Y', '%d %b %Y', '%Y-%m-%d'):
            try:
                return datetime.strptime(str(value).strip(), fmt).date()
            except ValueError:
                continue

        return date.today()

    @staticmethod
    def _record_to_price(record):
        crop_name = (record.get('commodity') or '').strip()
        mandi_name = (record.get('market') or '').strip()
        state = (record.get('state') or '').strip()

        if not crop_name or not mandi_name or not state:
            return None

        return PriceCache(
            crop_name=crop_name,
            mandi_name=mandi_name,
            state=state,
            min_price=AgmarknetService._to_float(record.get('min_price')),
            max_price=AgmarknetService._to_float(record.get('max_price')),
            modal_price=AgmarknetService._to_float(record.get('modal_price')),
            arrival_quantity=AgmarknetService._to_float(record.get('arrival_quantity')),
            price_date=AgmarknetService._parse_price_date(record.get('arrival_date')),
            fetched_at=datetime.utcnow()
        )

    @staticmethod
    def _save_prices(prices):
        saved_prices = []

        for price in prices:
            existing = PriceCache.query.filter_by(
                crop_name=price.crop_name,
                mandi_name=price.mandi_name,
                state=price.state,
                price_date=price.price_date
            ).first()

            if existing:
                existing.min_price = price.min_price
                existing.max_price = price.max_price
                existing.modal_price = price.modal_price
                existing.arrival_quantity = price.arrival_quantity
                existing.fetched_at = datetime.utcnow()
                saved_prices.append(existing)
            else:
                db.session.add(price)
                saved_prices.append(price)

        db.session.commit()
        return saved_prices

    @staticmethod
    def _build_params(commodity=None, state=None, market=None, date_from=None, limit=None, offset=0):
        row_limit = max(1, min(int(limit or Config.AGMARKNET_LIVE_LIMIT), 10000))
        if AgmarknetService._using_sample_key():
            row_limit = min(row_limit, 10)

        params = {
            'api-key': AgmarknetService._active_api_key(),
            'format': 'json',
            'offset': int(offset or 0),
            'limit': row_limit
        }

        if commodity:
            params['filters[commodity]'] = commodity
        if state:
            params['filters[state]'] = state
        if market:
            params['filters[market]'] = market
        if date_from:
            params['filters[arrival_date]'] = date_from

        return params

    @staticmethod
    def fetch_live_prices(commodity=None, state=None, market=None, date_from=None, limit=None, offset=0):
        """
        Fetch current mandi prices from data.gov.in's Agmarknet resource.
        Returns a metadata dict so routes can explain whether the live API or a
        limited public sample key was used.
        """
        if not AgmarknetService._active_api_key():
            return {
                'ok': False,
                'prices': [],
                'error': 'AGMARKNET_API_KEY is not configured.'
            }

        params = AgmarknetService._build_params(
            commodity=commodity,
            state=state,
            market=market,
            date_from=date_from,
            limit=limit,
            offset=offset
        )

        try:
            response = requests.get(AgmarknetService.BASE_URL, params=params, timeout=30)
            if response.status_code == 403:
                return {
                    'ok': False,
                    'prices': [],
                    'status_code': 403,
                    'error': 'The Agmarknet/data.gov.in API rejected the API key.'
                }

            response.raise_for_status()
            data = response.json()

            if data.get('status') not in (None, 'ok'):
                return {
                    'ok': False,
                    'prices': [],
                    'status': data.get('status'),
                    'error': data.get('message') or 'Agmarknet API returned an error.'
                }

            prices = []
            for record in data.get('records', []):
                price = AgmarknetService._record_to_price(record)
                if price:
                    prices.append(price)

            saved_prices = AgmarknetService._save_prices(prices) if prices else []
            saved_prices.sort(key=lambda price: (price.price_date, price.fetched_at), reverse=True)

            return {
                'ok': True,
                'prices': saved_prices,
                'source': 'agmarknet_sample' if AgmarknetService._using_sample_key() else 'agmarknet_live',
                'using_sample_key': AgmarknetService._using_sample_key(),
                'api_updated_at': data.get('updated_date'),
                'total': data.get('total', 0),
                'count': len(saved_prices),
                'limit': data.get('limit'),
                'offset': data.get('offset')
            }

        except requests.RequestException as e:
            return {
                'ok': False,
                'prices': [],
                'error': f'Error fetching from Agmarknet: {e}'
            }
        except Exception as e:
            db.session.rollback()
            return {
                'ok': False,
                'prices': [],
                'error': f'Error processing Agmarknet data: {e}'
            }

    @staticmethod
    def fetch_prices(commodity=None, state=None, market=None, date_from=None, date_to=None):
        """
        Backward-compatible helper used by scheduled alert checks.
        """
        result = AgmarknetService.fetch_live_prices(
            commodity=commodity,
            state=state,
            market=market,
            date_from=date_from,
            limit=Config.AGMARKNET_LIVE_LIMIT
        )
        return result['prices'] if result.get('ok') else None

    @staticmethod
    def fetch_reference_values(field, filters=None, limit=None):
        filters = filters or {}
        params = AgmarknetService._build_params(
            commodity=filters.get('commodity'),
            state=filters.get('state'),
            market=filters.get('market'),
            limit=limit or Config.AGMARKNET_OPTIONS_LIMIT
        )

        try:
            response = requests.get(AgmarknetService.BASE_URL, params=params, timeout=30)
            response.raise_for_status()
            data = response.json()
            values = {
                str(record.get(field, '')).strip()
                for record in data.get('records', [])
                if str(record.get(field, '')).strip()
            }
            return {
                'ok': data.get('status') in (None, 'ok'),
                'values': sorted(values),
                'source': 'agmarknet_sample' if AgmarknetService._using_sample_key() else 'agmarknet_live',
                'using_sample_key': AgmarknetService._using_sample_key(),
                'api_updated_at': data.get('updated_date'),
                'total': data.get('total', 0)
            }
        except requests.RequestException as e:
            return {
                'ok': False,
                'values': [],
                'error': f'Error fetching reference values: {e}'
            }

    @staticmethod
    def get_cached_prices(crop_name, mandi_name, days=30):
        """Get cached prices for analysis."""
        from datetime import timedelta

        since = date.today() - timedelta(days=days)
        prices = PriceCache.query.filter(
            PriceCache.crop_name.ilike(f'%{crop_name}%'),
            PriceCache.mandi_name.ilike(f'%{mandi_name}%'),
            PriceCache.price_date >= since
        ).order_by(PriceCache.price_date.desc()).all()

        return prices
