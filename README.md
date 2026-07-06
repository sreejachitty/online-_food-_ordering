# Foodie Restaurant Website

Foodie is a Django restaurant website and online food ordering system inspired by the provided video. It includes a dark restaurant home page, menu, customer login/register, cart, checkout, order history, dashboard, table booking, contact messages, demo data, and Django admin backend.

## Run in VS Code

1. Open this folder in VS Code.
2. Open the terminal.
3. Create a virtual environment:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

4. Install Django:

```powershell
pip install -r requirements.txt
```

5. Prepare the database and demo data:

```powershell
python manage.py migrate
python manage.py seed_data
```

6. Start the project:

```powershell
python manage.py runserver
```

Open http://127.0.0.1:8000/

## Demo Login

Customer:

- Username: `customer`
- Password: `Customer@123`

Admin:

- Username: `admin`
- Password: `Admin@12345`

Admin panel: http://127.0.0.1:8000/admin/
