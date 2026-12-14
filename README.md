# YouTube Downloader (dlyt)

A mobile-friendly web app to download YouTube videos. Paste a link, select quality, download instantly.

## Quick Start

### Local Development
```bash
./run.sh
```
Then open http://localhost:5000 on your phone (use your computer's IP address).

### Docker
```bash
docker build -t dlyt .
docker run -p 5000:5000 dlyt
```

### Deploy to Cloud (Render, Railway, Fly.io, etc.)
Push to GitHub and connect your repository. The Dockerfile handles everything.

## Features
- Mobile-first responsive UI
- Paste from clipboard button
- Video preview with thumbnail/title/duration
- Quality selection (multiple formats)
- Direct download to phone
- Works offline (service worker)
- Installable as PWA (add to home screen)

## Requirements
- Python 3.11+
- ffmpeg (for merging formats)
- yt-dlp

## Notes
- For personal use only
- Respect YouTube's Terms of Service and copyright laws
- Some videos may not be downloadable due to restrictions