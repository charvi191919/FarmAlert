# FarmAlert Frontend

## Setup Instructions

### 1. Install Dependencies
```bash
npm install
```

### 2. Configure Environment
```bash
cp .env.example .env
# Edit .env with your API URL
```

### 3. Start Development Server
```bash
npm start
```

The app will be available at `http://localhost:3000`

### 4. Build for Production
```bash
npm run build
```

## Features

- **Responsive Design**: Works on mobile, tablet, and desktop
- **Real-time Price Data**: Fetches from Agmarknet API
- **Interactive Charts**: Price trends visualization
- **SMS/Email Notifications**: Via Twilio and EmailJS
- **Multi-language Support**: Ready for Hindi and regional languages

## Tech Stack

- React 18
- React Router 6
- Tailwind CSS
- Axios
- Chart.js
- Lucide React Icons
