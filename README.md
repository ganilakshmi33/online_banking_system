# Secure Online Banking System

A web-based banking application developed using Python and Django. This project allows users to manage basic banking operations such as deposits, withdrawals, money transfers, and transaction history through a web interface.

## Project Overview

The Secure Online Banking System is designed to demonstrate basic banking operations with user authentication, transaction management, OTP verification, and administrative management.

## Technologies Used

- **Backend:** Python, Django
- **Frontend:** HTML, CSS
- **Database:** MySQL
- **Security:** Django Authentication, Password Hashing, Django Axes, OTP Verification
- **Development Tools:** VS Code, Git, GitHub

## Features

### User Features
- User Registration and Login
- User Dashboard
- Bank Account Creation
- Deposit Money
- Withdraw Money
- Transfer Money Between Accounts
- OTP Verification for High-Value Transfers
- Transaction History
- Transaction Search and Filtering
- Profile View and Update
- Change Password
- Forgot Password / Password Reset

### Security Features
- Password hashing through Django authentication
- Login attempt protection using Django Axes
- OTP verification for high-value transfers
- OTP expiration and attempt limits
- Login-protected banking operations
- Database transaction handling for banking operations

### Admin Features
- Django Admin Panel
- Manage Users
- View Bank Accounts
- View Transactions
- View OTP Records

## Project Structure

```text
OnlineBanking/
│
├── accounts/
│   ├── migrations/
│   ├── templates/
│   │   └── accounts/
│   ├── admin.py
│   ├── forms.py
│   ├── models.py
│   ├── urls.py
│   └── views.py
│
├── config/
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
│
├── venv/
├── .env
├── .gitignore
├── manage.py
└── README.md
```

## Installation and Setup

### 1. Clone the Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd OnlineBanking
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
```

### 3. Activate Virtual Environment

Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### 4. Install Dependencies

```bash
pip install django
pip install mysqlclient
pip install python-dotenv
pip install django-axes
```

### 5. Configure Environment Variables

Create a `.env` file in the project root and configure your own database credentials and Django secret key.

```env
SECRET_KEY=your_django_secret_key
DB_NAME=your_database_name
DB_USER=your_mysql_username
DB_PASSWORD=your_mysql_password
DB_HOST=localhost
DB_PORT=3306
```

Never upload your actual `.env` file or credentials to GitHub.

### 6. Create MySQL Database

Open MySQL and run:

```sql
CREATE DATABASE your_database_name;
```

Use the same database name in your `.env` file.

### 7. Apply Migrations

```bash
python manage.py migrate
```

### 8. Create Admin Account

```bash
python manage.py createsuperuser
```

### 9. Run the Development Server

```bash
python manage.py runserver
```

Open the application:

http://127.0.0.1:8000/

Admin Panel:

http://127.0.0.1:8000/admin/

## Future Improvements

- Real email integration for password reset and transaction notifications
- Additional automated security testing
- Deployment to a production hosting platform

## Project Status

Developed as a learning and portfolio project to demonstrate Python, Django, database management, authentication, and web application development.

**Note:** This is an educational banking application, not a real banking platform. It is not intended for handling real money or financial transactions.