# Guess My Aura 2027

FastAPI + SQLite. Needs Python 3.10 or newer.

## Run

    python -m venv .venv
    source .venv/bin/activate        # Windows: .venv\Scripts\activate
    pip install -r requirements.txt
    export ADMIN_PASSWORD='choose-a-long-password'   # PowerShell: $env:ADMIN_PASSWORD='...'
    uvicorn app.main:app --reload

- Game: http://localhost:8000
- Saved photos: http://localhost:8000/admin (username `admin`)

The admin page stays locked if ADMIN_PASSWORD is not set.

## Test

    pip install -r requirements-dev.txt
    python -m pytest

## Docker

    docker build -t aura .
    docker run -p 8000:8000 -e ADMIN_PASSWORD='choose-a-long-password' -v aura-data:/data aura

## Before going public

- Use HTTPS (needed for the live camera, and to protect the admin password).
- Add rate limiting at your host or reverse proxy.
- Tell players how their photos are used and how to ask for deletion.
- Photos are saved only when the player ticks the box.
