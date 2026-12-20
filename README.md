# CareTrack — Customer Success & Support CRM

CareTrack is an original customer success workspace for managing customer records, support tickets, priorities, and follow-ups.

## Features
- Customer directory and contact details
- Create and track support tickets
- Ticket priority and status workflow
- Customer follow-up notes
- Dashboard metrics and ticket search
- SQLite database with a Flask REST API

## Tech stack
Python, Flask, SQLite, HTML, CSS, JavaScript.

## Run locally
```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python app.py
```
Open http://127.0.0.1:5000.

## API
`GET /api/summary`, `GET/POST /api/customers`, `GET/POST /api/tickets`,
`PATCH /api/tickets/<id>`, and customer notes endpoints.

This is an MVP for demonstration. Production deployment should add authentication,
authorization, tests, audit logging, and secure configuration.

Maintained by [Vital1506](https://github.com/Vital1506).
