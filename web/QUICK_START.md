# Quick Start - Web Version

## 1. Install Dependencies

```bash
# Activate virtual environment
.\venv\Scripts\activate

# Install Flask (if not already installed)
pip install flask flask-cors
```

## 2. Start the Server

```bash
python web_app.py
```

You should see:
```
============================================================
SIMULACRA RANCHER - Web Server
============================================================
Starting Flask server on port 8080
Internal IP: 192.168.1.21
External Port: 80870 (forwarded to internal 8080)
...
```

## 3. Open in Browser

**Local (same computer):**
- Open http://localhost:8080

**Internal Network (same Wi-Fi):**
- Open http://192.168.1.21:8080

**External (from anywhere):**
- Open http://YOUR_PUBLIC_IP:80870
- Find your public IP: https://whatismyipaddress.com/
- Make sure port forwarding is active on your router

## 4. Play!

- **Left side (70%):** All game buttons (Hatch, Buildings, etc.)
- **Right side (30%):** Event log (scrolling)
- **Top bar:** Resources (Cycles, Bitcoins, Silicon, Drones)
- **Bottom nav:** Switch views (Overview, Drones, Buildings, Research)

## Features

✅ **Responsive Design**
- Automatically scales to screen size
- Touch-friendly buttons (44px minimum on mobile)
- Works on phones, tablets, and desktops

✅ **Real-time Updates**
- Game state updates every second
- Event log shows all game events
- Color-coded events (green=good, red=bad, etc.)

✅ **All Core Actions**
- Hatch loot boxes
- Purchase buildings
- Save game
- View drones (coming soon)
- Research (coming soon)

## Troubleshooting

**"Connection refused" on mobile:**
- Make sure both devices are on the same Wi-Fi network (for internal access)
- Check Windows Firewall (allow port 8080)
- Verify port forwarding is active on your router (external port 80870 -> internal 8080)
- Check that your router is forwarding to the correct internal IP (192.168.1.21)

**UI looks broken:**
- Hard refresh: `Ctrl+F5` (desktop) or clear cache (mobile)
- Check browser console for errors (`F12`)

**Game not updating:**
- Check server console for errors
- Make sure game loop is running (should see no errors)

