# PITWALL — Formula 1 Management System

This is the revised version of the team's original PITWALL Python project. It keeps the original dark racing UI, dashboard artwork, embedded circuit layouts, Drivers page, Teams page, Calendar and Fan Guide, and adds the missing application functionality.

## Requirements

- Python 3.10 or newer
- No third-party Python packages are required.

## Run the application

1. Extract the project folder.
2. If the previous version is still running in a terminal, stop it with `Ctrl+C` first. The application uses port `8000` by default.
3. Open a terminal in this folder.
4. Run:

   ```bash
   python run.py
   ```

5. Open `http://127.0.0.1:8000/login` in your browser.

The SQLite database (`pitwall.db`) is created automatically in the `data` folder on first run and is populated with demonstration teams, drivers, circuits, races and ticket categories.

## Demo accounts

**Administrator**

- Email: `admin@pitwall.local`
- Password: `Admin123!`

**Fan**

- Email: `fan@pitwall.com`
- Password: `f1fan123`

Fans can also create a new account from the Register link on the login page.

## Included functionality

- Fan registration, login and logout with hashed passwords and database-backed sessions.
- Role-restricted administrator area.
- Create, view, update and delete Teams, Drivers, Circuits, Races and Ticket Inventory.
- Fan ticket booking with capacity checks and unique booking references.
- Fan booking history and cancellation before race day.
- Administrator booking search and in-person payment confirmation.
- Race result entry, including DNF, with automatic points calculation.
- Driver and constructor standings based on stored race results.
- Dynamic Drivers, Teams and Calendar pages backed by SQLite.
- Race Results page and Formula 1 Fan Guide.

## Important prototype notes

- This is a local academic prototype. It does not connect to an official Formula 1 live-data feed.
- Ticket reservations are recorded locally; there is no online payment gateway.
- Seeded championship records are demonstration data and should be reviewed/updated by the project team.
- Change the demo administrator password before using the app outside a classroom demonstration.

## Troubleshooting

If the terminal reports that port `8000` is already in use, stop the older PITWALL server with `Ctrl+C` and run this version again. Do not run two versions on the same port simultaneously.

## Admin page password

Sign in with the administrator account, open **Admin**, then enter the page password: `Race@2027`.
To change it, set the `PITWALL_ADMIN_PASSWORD` environment variable before running.

## SQL Server

Run `pip install pyodbc`, check `SQL_SERVER` in `pitwall/config.py`, then `python run.py`.
The site reads and writes the `Pitwall` database (Windows authentication).

## Project structure

| Folder | Contents |
| --- | --- |
| `pitwall/auth` | Register, login, sessions |
| `pitwall/admin` | Admin page, password, add / update / delete |
| `pitwall/season` | Dashboard, drivers, teams, calendar, guide |
| `pitwall/bookings` | Ticket booking and cancellation |
| `pitwall/results` | Results, points, standings |
| `pitwall/database` | Schema and seed data |
| `pitwall/ui` | Layout, styles, images |
| `data` | SQLite database |
| `docs` | Phase 1 document and Jira import file |
