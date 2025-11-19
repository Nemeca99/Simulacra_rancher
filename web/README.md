# Simulacra Rancher - Web Version

## Setup

1. **Install dependencies:**
```bash
pip install flask flask-cors
```

2. **Start the server:**
```bash
python web_app.py
```

3. **Open in browser:**
- Local: http://localhost:8080
- Internal Network: http://192.168.1.21:8080
- External: http://YOUR_PUBLIC_IP:80870 (requires port forwarding)

## Features

- ✅ Responsive design (mobile & desktop)
- ✅ Touch-friendly buttons (44px minimum on mobile)
- ✅ Auto-scaling UI (CSS media queries)
- ✅ REST API backend (Flask)
- ✅ Real-time game state updates
- ✅ Event log (right side)
- ✅ All building buttons (left side, organized by category)

## File Structure

```
web/
├── static/
│   ├── index.html    # Main HTML
│   ├── style.css     # Responsive CSS (mobile-first)
│   └── app.js        # JavaScript client
└── web_app.py        # Flask backend server
```

## API Endpoints

- `GET /api/game/state` - Get current game state
- `POST /api/game/actions/hatch` - Open loot box
- `POST /api/game/actions/save` - Save game
- `GET /api/game/buildings` - Get all building info
- `POST /api/game/buildings/<type>` - Purchase building
- `GET /api/game/drones` - Get all drones

## Mobile Testing

1. Find your computer's IP address
2. On mobile device, open browser to `http://YOUR_IP:5000`
3. Make sure both devices are on same network

## Responsive Breakpoints

- **Mobile:** < 768px (vertical stacking, large touch targets)
- **Desktop:** >= 768px (3-column grid, smaller buttons)
- **Large Desktop:** >= 1200px (more padding, larger text)

