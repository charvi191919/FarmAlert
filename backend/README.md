# FarmAlert Backend API

## Setup Instructions

### 1. Create Virtual Environment
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Configure Environment
```bash
cp .env.example .env
# Edit .env with your API keys
```

### 4. Run the Application
```bash
python app.py
```

The API will be available at `http://localhost:5000`

## API Endpoints

### Authentication
- `POST /api/auth/register` - Register new user
- `POST /api/auth/login` - Login user
- `GET /api/auth/profile` - Get user profile
- `PUT /api/auth/profile` - Update user profile

### Alerts
- `GET /api/alerts/` - Get all alerts
- `POST /api/alerts/` - Create new alert
- `GET /api/alerts/<id>` - Get single alert
- `PUT /api/alerts/<id>` - Update alert
- `DELETE /api/alerts/<id>` - Delete alert
- `POST /api/alerts/<id>/pause` - Pause alert
- `POST /api/alerts/<id>/resume` - Resume alert
- `GET /api/alerts/stats` - Get alert statistics

### Prices
- `GET /api/prices/crops` - Get list of crops
- `GET /api/prices/states` - Get list of states
- `GET /api/prices/mandis?state=<state>` - Get mandis for state
- `GET /api/prices/current` - Get current prices
- `GET /api/prices/trends` - Get price trends

### Dashboard
- `GET /api/dashboard/summary` - Get dashboard summary
- `GET /api/dashboard/activity` - Get activity feed

### Notifications
- `GET /api/notifications/history` - Get notification history
- `POST /api/notifications/test` - Send test notification

## Scheduled Jobs

The application runs a daily price check at 6:00 AM using APScheduler.

## Deployment

### Render
1. Connect your GitHub repo to Render
2. Set environment variables in Render dashboard
3. Deploy using the provided Procfile

### Railway
1. Connect your GitHub repo to Railway
2. Set environment variables
3. Deploy automatically
