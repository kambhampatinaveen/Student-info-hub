# Student Info Hub – Excel Only (Flask + openpyxl)

A minimal student management app that stores all data in **students.xlsx** using **openpyxl**.
- Students: login with ID + password, view profile, change password.
- Admin: login, search, add, view, edit, delete students.

## Quick Start

```bash
python -m venv venv
venv\Scripts\activate    # Windows
# source venv/bin/activate # macOS/Linux

pip install -r requirements.txt
python app.py
```

App runs at http://127.0.0.1:5000

### Admin Login (default)
- username: `admin`
- password: `admin123`

You can change these with environment variables:
```bash
set ADMIN_USERNAME=myadmin
set ADMIN_PASSWORD=mysecret
set SECRET_KEY=some-random-string
python app.py
```

### Notes
- Excel file: `students.xlsx` in the project root.
- Passwords are stored as secure hashes (Werkzeug).
- To preload students, use the Admin panel (Add Student).