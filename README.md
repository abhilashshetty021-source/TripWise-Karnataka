# TripWise Karnataka — Tourism Intelligence Dashboard

A Flask-based, responsive tourism dashboard for a Karnataka tourist-place discovery and crowd-planning student project.

## Features
- Curated destination directory with district, category, approximate coordinates, best season, duration, tips and image.
- Search, district and experience filters.
- Interactive Karnataka map (Leaflet + OpenStreetMap).
- Date-based indicative crowd score and five quieter dates in the next 30 days.
- Current weather from Open-Meteo (internet required) and local time in Asia/Kolkata.
- Visitor feedback form with JSON-file persistence.
- Responsive layout for desktop, tablet and mobile.

## Run on Windows (Python IDLE or terminal)
1. Extract this ZIP.
2. Open Command Prompt in the `tripwise_karnataka` folder.
3. Install dependencies:
   ```bash
   py -m pip install -r requirements.txt
   ```
4. Start the website:
   ```bash
   py app.py
   ```
5. Open `http://127.0.0.1:5000` in Chrome.

You can also open `app.py` in IDLE and press F5 after installing Flask.

## Deploy online with Render
- Push the contents of this folder to a GitHub repository.
- Create a Render Web Service from that repository.
- Build command: `pip install -r requirements.txt`
- Start command: `gunicorn app:app`

For persistent reviews on a hosted service, attach persistent storage or replace the JSON file with a database; ephemeral hosting files may reset on redeploy/restart.

## Important accuracy notes
- The directory is a curated selection of major and regional attractions, not a verified exhaustive list of every tourist site in Karnataka. Expand `PLACES` in `app.py` to add destinations.
- Crowd scores are transparent illustrative calendar heuristics, not live footfall, official crowd data, or a trained machine-learning model. Label them as estimates in project demonstrations.
- Visitor reviews labelled “Demo feedback” are sample placeholders, not genuine customer testimonials. New submitted feedback is stored locally in `data/feedback.json`.
- Weather is fetched live from Open-Meteo when internet access is available; it may fail offline. Local time is displayed in India Standard Time.
- Destination photos use remote Unsplash image URLs and require internet. Replace them with verified destination photographs if you have permission to use them.
- Check official sources for current opening hours, entry fees, permits, closures, ferry/trek access and safety advisories before travel. This is an academic project, not an official tourism service.
