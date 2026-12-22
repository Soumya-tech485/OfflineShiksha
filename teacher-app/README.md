# OfflineShiksha Teacher App

Mobile-optimized Progressive Web App (PWA) for teachers.

## Install on phone

1. Start the hub: `./run.sh`
2. Get your laptop's IP: `hostname -I | awk '{print $1}'` (e.g. 192.168.1.5)
3. On your phone (same Wi-Fi), open Chrome → `http://192.168.1.5:8000/teacher-app/`
4. Tap **⋮ menu → Add to Home screen**
5. Open the app icon → enter hub URL and PIN (default: 1234)

## Features

- **Dashboard**: Class overview, misconception heatmap, who needs help
- **Broadcast**: Send assignments to a specific class
- **Requests**: See content requests from students
- **Export**: Anonymized class-level aggregates (DPDP-safe)

## Works offline

The app caches on first load. Dashboard data updates when you reconnect to the hub.

## Production deployment

For remote access, run the hub on a cloud server (e.g. Railway, Render, DigitalOcean) and point the app to that URL.
