# MySQL Workbench setup

The project supports SQLite locally and MySQL when `MYSQL_DATABASE` is set. Passwords are stored by Django as salted hashes, never as plain text.

## 1. Create the database in Workbench

Open `database/mysql_workbench_setup.sql` in MySQL Workbench. Replace `CHANGE_THIS_STRONG_PASSWORD` with a strong password, then run the script as a MySQL administrator.

## 2. Configure Django

From PowerShell in `M:\Project`:

```powershell
$env:MYSQL_DATABASE="lingo"
$env:MYSQL_USER="lingo_user"
$env:MYSQL_PASSWORD="your-real-password"
$env:MYSQL_HOST="127.0.0.1"
$env:MYSQL_PORT="3306"
python manage.py migrate
python manage.py runserver
```

## 3. Password reset API

Request a reset:

```http
POST /api/password-reset/
Content-Type: application/json

{"email":"customer@example.com"}
```

Confirm it with the returned development token:

```http
POST /api/password-reset/confirm/
Content-Type: application/json

{"uid":"...","token":"...","new_password":"new-strong-password"}
```

In production, configure email delivery and send the reset token by email instead of exposing development tokens. The existing API returns a generic response for unknown email addresses to avoid account discovery.
