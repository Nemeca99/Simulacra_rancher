# Deployment Guide - Simulacra Rancher Web Server

## Port Forwarding Configuration

Your router is configured with:
- **Internal IP:** 192.168.1.21 (Static/Reserved IP - always assigned to this PC)
- **Internal Port:** 8080
- **External Port:** 80870
- **Protocol:** TCP
- **MAC Address:** d85ed384052c (for IP reservation)

**Note:** The static IP reservation ensures your PC always gets 192.168.1.21, so port forwarding will always work correctly even after router restarts or network changes.

## Access URLs

### Local (Same Computer)
```
http://localhost:8080
```

### Internal Network (Same Wi-Fi)
```
http://192.168.1.21:8080
```

### External (From Anywhere)
```
http://YOUR_PUBLIC_IP:80870
```

**To find your public IP:**
- Visit: https://whatismyipaddress.com/
- Or check your router's admin panel

## Security Considerations

⚠️ **WARNING:** Running Flask with `debug=True` exposes your server to the internet. For production:

1. **Disable debug mode:**
   ```python
   app.run(debug=False, host='0.0.0.0', port=8080)
   ```

2. **Use a reverse proxy (recommended):**
   - Nginx or Apache in front of Flask
   - Handles SSL/TLS (HTTPS)
   - Better security and performance

3. **Add authentication:**
   - Flask-Login for user sessions
   - API keys for API endpoints
   - Rate limiting

4. **Firewall rules:**
   - Only allow necessary ports
   - Block direct access to Flask port from external IPs
   - Use reverse proxy for external access

## Testing Port Forwarding

1. **From internal network:**
   ```bash
   curl http://192.168.1.21:8080
   ```

2. **From external network (different Wi-Fi/mobile data):**
   ```bash
   curl http://YOUR_PUBLIC_IP:80870
   ```

3. **Check if port is open:**
   - Visit: https://www.yougetsignal.com/tools/open-ports/
   - Enter your public IP and port 80870

## Troubleshooting

**Can't access from external network:**
- Verify port forwarding is active on router
- Check Windows Firewall (allow port 8080)
- Ensure router forwards to correct internal IP (192.168.1.21)
- Verify static IP reservation is active (PC should always get 192.168.1.21)
- Check that PC's MAC address matches reservation (d85ed384052c)
- Some ISPs block incoming connections (CGNAT) - may need VPN or tunnel

**Connection timeout:**
- Check if Flask is running: `netstat -an | findstr 8080`
- Verify router port forwarding rules
- Test from internal network first

**"Connection refused":**
- Flask might not be listening on `0.0.0.0`
- Check `web_app.py` has `host='0.0.0.0'`
- Windows Firewall might be blocking

## Production Deployment (Future)

For a production setup, consider:

1. **WSGI Server:**
   - Gunicorn (Linux/Mac)
   - Waitress (Windows/Linux/Mac)
   - uWSGI

2. **Reverse Proxy:**
   - Nginx (recommended)
   - Apache
   - Caddy (auto-HTTPS)

3. **SSL/TLS:**
   - Let's Encrypt (free certificates)
   - Cloudflare (free SSL + CDN)

4. **Process Manager:**
   - systemd (Linux)
   - Supervisor
   - PM2 (Node.js-based, works for Python too)

Example Nginx config:
```nginx
server {
    listen 80;
    server_name your-domain.com;
    
    location / {
        proxy_pass http://127.0.0.1:8080;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

