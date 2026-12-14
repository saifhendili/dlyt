#!/bin/bash

cd /home/saif/projects/dlyt

if [ ! -d "venv" ]; then
    python3 -m venv venv
fi

source venv/bin/activate
pip install -r requirements.txt

echo "Starting server on http://0.0.0.0:5000"
echo "Access from your phone at http://<your-ip>:5000"
gunicorn -w 4 -b 0.0.0.0:5000 app:app