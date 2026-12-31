# Simple E-commerce Store (Django)

A beginner-friendly internship task project built with Django, HTML, CSS and JavaScript.

## Features
- Product listing and product details
- Session-based shopping cart (add, update quantity, remove)
- User registration, login and logout
- Checkout and order processing
- Orders saved in SQLite database
- Django admin to manage products and orders

## Requirements
- Python 3.10 or later
- pip

## Setup (Windows / VS Code)

Open the folder containing `manage.py` in VS Code, then run:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Open http://127.0.0.1:8000/ for the store.
Open http://127.0.0.1:8000/admin/ to add products and view orders.

If PowerShell blocks activation, run this once in the current terminal:
```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\venv\Scripts\Activate.ps1
```

## Add products
1. Start the server.
2. Visit `/admin/` and sign in with the superuser account.
3. Choose **Products → Products → Add product**.
4. Enter name, description, price, stock and optional image URL.
5. Save, then return to the store homepage.

## GitHub submission
Do not upload the `venv` folder or your local `db.sqlite3` file. The `.gitignore` file already excludes them.

```bash
git init
git add .
git commit -m "Complete simple e-commerce store"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/simple-ecommerce-store.git
git push -u origin main
```

Replace `YOUR-USERNAME` with your GitHub username. Create an empty GitHub repository first (do not add a README, licence or .gitignore there).

## Important
This is an educational internship-task project. Checkout records an order in the database; it does not collect online payments or connect to a shipping provider.
