# KanMind Backend

KanMind is a Django REST API for managing collaborative Kanban boards. Teams can organize tasks by status and priority, set due dates, assign reviewers, and discuss work through comments. The API also supports user registration and token-based login.

KanMind is intended for small teams and project groups that need a shared task workflow, as well as developers building a web or mobile client for a Kanban application.

## Prerequisites

- Python 3.13 (tested with Python 3.13.14)
- Git

## Quickstart

### 1. Clone the repository

```bash
git clone https://github.com/janosch-pueschel/kanmind.git
cd kanmind
```

### 2. Create a virtual environment

**macOS / Linux**

```bash
python3 -m venv .venv
```

**Windows**

```powershell
python -m venv .venv
```

### 3. Activate the virtual environment

**macOS / Linux**

```bash
source .venv/bin/activate
```

**Windows (PowerShell)**

```powershell
.\.venv\Scripts\Activate.ps1
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure environment variables

Create a `.env` file in the project root by copying the provided `.env.example` file.

**macOS / Linux**

```bash
cp .env.example .env
```

**Windows (PowerShell)**

```powershell
Copy-Item .env.example .env
```

Generate a unique Django secret key:

```bash
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

Open the `.env` file and replace the placeholder with your generated secret key:

```dotenv
SECRET_KEY='your-generated-secret-key'
```

Keep your `.env` file private and never commit it to version control.

### 6. Apply database migrations

```bash
python manage.py migrate
```

### 7. Create a superuser (optional)

Create an administrator account to access the Django admin panel.

```bash
python manage.py createsuperuser
```

### 8. Start the development server

```bash
python manage.py runserver
```

The development server is now running locally.

- **Server URL:** `http://127.0.0.1:8000/`
- **API Base URL:** `http://127.0.0.1:8000/api/`
- **Django Admin:** `http://127.0.0.1:8000/admin/`
