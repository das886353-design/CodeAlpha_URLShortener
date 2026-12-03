# Task 1: Simple URL Shortener (Flask + SQLite)

## Run
    pip install -r requirements.txt
    python app.py
Open http://127.0.0.1:5000

## API
| Method | Route | Description |
|---|---|---|
| POST | /api/shorten | Body: `{"url": "...", "custom_code": "optional"}` -> returns short code |
| GET | /<code> | Redirects to the original URL (counts clicks) |
| GET | /api/stats/<code> | Original URL + click count |

## Example
    curl -X POST http://127.0.0.1:5000/api/shorten -H "Content-Type: application/json" -d '{"url":"https://github.com"}'
