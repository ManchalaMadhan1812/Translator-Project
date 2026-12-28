-- Run this script in MySQL Workbench as an administrator.
-- Replace the example password before running it.
CREATE DATABASE IF NOT EXISTS lingo CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

CREATE USER IF NOT EXISTS 'lingo_user'@'localhost' IDENTIFIED BY 'CHANGE_THIS_STRONG_PASSWORD';
GRANT ALL PRIVILEGES ON lingo.* TO 'lingo_user'@'localhost';
FLUSH PRIVILEGES;

-- Django creates the tables, indexes, and secure password-hash fields:
--   set MYSQL_DATABASE=lingo
--   set MYSQL_USER=lingo_user
--   set MYSQL_PASSWORD=your-real-password
--   python manage.py migrate
