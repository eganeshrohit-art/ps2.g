# RoboFiesta Official Website

A mobile-first RoboFiesta event website with separate User and Admin portals, Flask sessions, and an SQLite registration database.

## Run locally (macOS / Linux)

```bash
cd RoboFiesta_Official_Website
python3 -m venv venv
source venv/bin/activate
python3 -m pip install -r requirements.txt
python3 app.py
```

Open http://127.0.0.1:5000. The first screen displays **User Login** and **Admin Login**.

## User portal

Students enter their name and mobile number. Their login session is used to fill their name and mobile number into each game registration. They then enter email, college, team name, team size, and choose a game. Each submitted registration is stored in `robofiesta.db`.

## Admin portal (temporary demo credentials)

- Mobile number: `8884897774`
- Password: `6MINPROJ` (uppercase)

The admin dashboard shows the total number of registrations and counts for every game. Use the joystick menu to open Student Registration or Manage Games. The admin login accepts the mobile number with or without spaces, parentheses, or hyphens. Keep this ZIP private and change the password if it is shared.

To set your own admin credentials before starting the app, set environment variables in the same Terminal window:

```bash
export ROBOFIESTA_ADMIN_PHONE='YOUR_ADMIN_MOBILE'
export ROBOFIESTA_ADMIN_PASSWORD='YOUR_PRIVATE_PASSWORD'
export FLASK_SECRET_KEY='A_LONG_RANDOM_SECRET'
python3 app.py
```

The app initializes the SQLite database automatically. Keep `robofiesta.db` safe because it contains student contact information. Do not publish the development server directly to the public internet; production deployment needs HTTPS, CSRF protection, secure secret management, backups, and a production WSGI server.

## Content organizers must replace

All unknown event details are placeholders. Update the fest date, venue, event rules/times/prizes, sponsor names, FAQ, and contact details before launch. Set the opening date in `static/script.js`.


## Admin game management (demo)
- Admin can add, edit and remove games from the dashboard.
- Each game accepts up to 20 team registrations by default.
- The dashboard shows registrations per game, remaining places and all registration details.
- Removing a game hides it from new registrations while preserving existing registration history.
- Data is stored locally in `robofiesta.db` (SQLite) in this project folder.
- Existing registrations from an earlier version of the demo database are retained.
