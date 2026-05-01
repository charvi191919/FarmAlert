# 🌾 FarmAlert - Crop Price Alert System

FarmAlert is a web-based application designed to empower Indian farmers and agricultural traders by delivering timely, automated crop price alerts. The platform allows farmers to set a desired target price for their crop at a specific mandi (APMC market), and receive instant notifications the moment market prices reach or exceed that goal.

## 🎯 Problem Statement

India's agricultural sector is home to over 140 million small and marginal farmers, the majority of whom lack reliable access to real-time market price data. As a result, farmers are often forced to sell their produce at whatever price is available at the time of harvest, frequently below fair market value.

**Key Challenges:**
- Dependence on middlemen and commission agents who control price information
- No mechanism to monitor price fluctuations over time across multiple mandis
- Inability to time sales strategically to maximize income
- Existing government portals are complex, desktop-focused, and not farmer-friendly

## 💡 Solution

FarmAlert enables farmers to create personalized price alerts in three simple steps:
1. **Select a crop** from 200+ commodities
2. **Choose their nearest mandi** from 3,000+ APMC markets
3. **Set a target price** along with a deadline

The system then takes over — checking Agmarknet prices every morning and triggering notifications the moment conditions are met.

## ✨ Core Features

### Target Price Alerts
- Farmers set a desired price per quintal for their crop at a chosen mandi
- Daily automated monitoring via scheduled cron jobs
- Instant SMS/Email notifications when target is reached

### Expired Alert Intelligence
When a deadline passes without the target being reached, FarmAlert sends:
- **Nearest Miss Report**: Highest price recorded during the period
- **Smart Revised Target**: Suggestion based on 30-day price average
- **Sell Warning**: Alert if prices are trending downward

### Alert Management Dashboard
- View, edit, pause, or delete active alerts
- Current price vs. target price visualization
- Days remaining countdown

### Multi-crop & Multi-mandi Support
- Create multiple alerts across different crops and mandis simultaneously
- Monitor entire portfolio from single dashboard

### SMS & Email Notifications
- **Twilio** integration for SMS alerts
- **EmailJS** integration for email alerts
- Works on basic mobile devices without smartphones

## 🛠 Technology Stack

| Component | Technology | Purpose |
|-----------|-----------|---------|
| Frontend | React.js | User interface — alert creation & dashboard |
| Backend | Python + Flask | REST API, business logic, alert engine |
| Database | SQLite | Store alerts, user data, price cache |
| Data Source | Agmarknet API | Live government mandi price data |
| Scheduler | APScheduler | Daily automated price check cron job |
| Notifications | Twilio + EmailJS | SMS and email alert delivery |
| Styling | Tailwind CSS | Responsive, mobile-first design |

## 📁 Project Structure

```
FarmAlert/
├── backend/                 # Python Flask API
│   ├── app.py              # Main application
│   ├── config.py           # Configuration
│   ├── requirements.txt    # Python dependencies
│   ├── models/             # Database models
│   │   ├── user.py
│   │   ├── alert.py
│   │   ├── price_cache.py
│   │   └── notification_log.py
│   ├── routes/             # API endpoints
│   │   ├── auth.py
│   │   ├── alerts.py
│   │   ├── prices.py
│   │   ├── dashboard.py
│   │   └── notifications.py
│   ├── services/           # Business logic
│   │   ├── agmarknet_service.py
│   │   ├── notification_service.py
│   │   └── price_checker.py
│   └── .env.example        # Environment variables template
│
├── frontend/               # React Application
│   ├── package.json
│   ├── tailwind.config.js
│   ├── public/
│   └── src/
│       ├── App.js
│       ├── index.js
│       ├── contexts/
│       │   └── AuthContext.js
│       ├── components/
│       │   ├── Layout.js
│       │   └── PrivateRoute.js
│       ├── pages/
│       │   ├── LandingPage.js
│       │   ├── Login.js
│       │   ├── Register.js
│       │   ├── Dashboard.js
│       │   ├── CreateAlert.js
│       │   ├── MyAlerts.js
│       │   ├── PriceExplorer.js
│       │   └── Profile.js
│       ├── services/
│       │   └── api.js
│       └── styles/
│           └── index.css
│
└── docs/                   # Documentation
```

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- Node.js 16+
- npm or yarn

### Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env with your API keys

# Run the application
python app.py
```

The API will be available at `http://localhost:5000`

### Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Configure environment
cp .env.example .env
# Edit .env with your API URL

# Start development server
npm start
```

The app will be available at `http://localhost:3000`

## 🔧 Configuration

### Required Environment Variables

Create a `.env` file in the `backend/` directory:

```env
# Flask
SECRET_KEY=your-secret-key
JWT_SECRET_KEY=your-jwt-secret

# Twilio (for SMS)
TWILIO_ACCOUNT_SID=your-account-sid
TWILIO_AUTH_TOKEN=your-auth-token
TWILIO_PHONE_NUMBER=your-twilio-number

# EmailJS (for Email)
EMAILJS_SERVICE_ID=your-service-id
EMAILJS_TEMPLATE_ID=your-template-id
EMAILJS_USER_ID=your-user-id

# Agmarknet API
AGMARKNET_API_KEY=your-data-gov-in-api-key
```

### Getting API Keys

1. **Twilio**: Sign up at [twilio.com](https://www.twilio.com) for free SMS credits
2. **EmailJS**: Register at [emailjs.com](https://www.emailjs.com) for email service
3. **Agmarknet API**: Get your free API key from [data.gov.in](https://data.gov.in)

## 📱 API Endpoints

### Authentication
- `POST /api/auth/register` - Register new user
- `POST /api/auth/login` - Login user
- `GET /api/auth/profile` - Get user profile
- `PUT /api/auth/profile` - Update profile

### Alerts
- `GET /api/alerts/` - List all alerts
- `POST /api/alerts/` - Create new alert
- `GET /api/alerts/<id>` - Get alert details
- `PUT /api/alerts/<id>` - Update alert
- `DELETE /api/alerts/<id>` - Delete alert
- `POST /api/alerts/<id>/pause` - Pause alert
- `POST /api/alerts/<id>/resume` - Resume alert

### Prices
- `GET /api/prices/crops` - List available crops
- `GET /api/prices/states` - List states
- `GET /api/prices/mandis?state=<state>` - List mandis
- `GET /api/prices/current` - Get current prices
- `GET /api/prices/trends` - Get price trends

## 🌐 Deployment

### Deploy Backend to Render
1. Push code to GitHub
2. Connect repo to [Render](https://render.com)
3. Set environment variables in Render dashboard
4. Deploy using the provided `Procfile`

### Deploy Frontend to Vercel/Netlify
1. Build the app: `npm run build`
2. Deploy the `build/` folder to [Vercel](https://vercel.com) or [Netlify](https://netlify.com)
3. Set `REACT_APP_API_URL` to your backend URL

## 📊 Project Timeline (8 Weeks)

| Week | Milestone |
|------|-----------|
| Week 1-2 | Agmarknet API integration, database schema, backend setup |
| Week 3-4 | Alert creation UI, user registration/login, backend alert logic |
| Week 5 | APScheduler cron job for daily automated price checks |
| Week 6 | Twilio SMS and EmailJS notification integration |
| Week 7 | Expired alert logic - nearest miss report, smart suggestions |
| Week 8 | UI polish, end-to-end testing, cloud deployment, demo |

## 📈 Expected Impact

- **Reduce financial losses** caused by uninformed, rushed selling decisions
- **Decrease dependency** on intermediaries who control price information
- **Enable strategic timing** of sales to maximize returns
- **Provide actionable guidance** even when market conditions are unfavorable
- **Serve as a scalable, low-cost tool** requiring only a basic mobile phone

## 🤝 Contributing

This is an undergraduate software engineering project. Contributions and feedback are welcome!

## 📄 License

MIT License - Free for educational and commercial use.

## 🙏 Acknowledgments

- **Agmarknet** (Govt. of India) for providing free agricultural price data
- **Twilio** for SMS infrastructure
- **EmailJS** for email delivery service

---

**FarmAlert** — Empowering Indian Farmers with Market Intelligence 🌾
