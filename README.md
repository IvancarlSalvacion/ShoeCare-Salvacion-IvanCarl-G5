# ShoeCare - Shoe Cleaning Service Management System

ShoeCare helps a shoe-cleaning business manage its service catalog, customer requests, and cleaning workflow. Customers submit shoe details and track request progress; staff and administrators process requests through pickup and in-store payment.

**Course:** CSIT327 Information Management 2
**Student:** Ivan Carl G. Salvacion
**Section:** CSIT327-G5

## Project links

- **Deployment:** [https://shoecare.onrender.com](https://shoecare.onrender.com)
- **GitHub repository:** [IvancarlSalvacion/ShoeCare-Salvacion-IvanCarl-G5](https://github.com/IvancarlSalvacion/ShoeCare-Salvacion-IvanCarl-G5)
- **Final SRS:** [`docs/ShoeCare-Salvacion-IvanCarl-G5-SRS.pdf`](docs/ShoeCare-Salvacion-IvanCarl-G5-SRS.pdf)

## Features implemented

- **Accounts:** customer registration, email/password login and logout, role-specific dashboards, and own-profile editing.
- **Customer requests:** browse active shoe-care services; submit requests with one or more shoe items, quantities, and optional photos; view request details and status history; edit or cancel pending requests; delete cancelled requests.
- **Staff workflow:** view requests, move each request through Pending, Received, Cleaning, Ready, and Completed, and schedule pickup dates.
- **Administration:** manage the service catalog, see customer/staff/request summaries, and access Django administration.
- **Pickup payment records:** when staff completes a request, record its total as paid using Cash or In-store. ShoeCare does not process online payments.
- **Hardening:** role and ownership checks, server-side validation, CSRF protection, transactional updates, confirmation for destructive actions, database constraints, and custom 403/404/500 pages.

## Known limitations and future work

- Monthly performance reports and date-range sorting/filtering are not implemented.
- Shoe and profile photo uploads are supported, but use local media storage unless the optional Supabase S3-compatible storage variables are configured. Render's local filesystem is ephemeral, so uploaded photos are not guaranteed to persist across deploys.
- Payment is recorded as an in-store transaction; there is no online payment gateway.
- The system does not send email or push notifications.

## Demonstration test accounts

Use these accounts only for testing the deployed application. These are test passwords, not personal credentials.

| Role | Username / Email | Test password |
|---|---|---|
| Admin | `testaccountadmin@gmail.com` | `123456admin` |
| Staff | `testaccountstaff@gmail.com` | `123456staff` |
| Customer | `testaccountcustomer@gmail.com` | `123456customer` |

The deployment build runs the idempotent `seed_demo` command to create demo accounts, services, and sample requests when they are not already present.

## Deployment steps

1. Connect this public GitHub repository to Render as a Python web service and deploy the `main` branch.
2. Set the build command to `./build.sh` and the start command to `gunicorn shoecare.wsgi:application`.
3. Configure `SECRET_KEY`, `DEBUG=False`, `DATABASE_URL` (the Supabase PostgreSQL connection string), and `DB_SSL_REQUIRE=True` as Render environment variables. Never commit production credentials.
4. Render provides `RENDER_EXTERNAL_HOSTNAME`; Django uses it for the allowed host and trusted HTTPS origin and keeps `DEBUG` disabled on Render.
5. The build script installs requirements, collects static files, applies migrations, and seeds the demo data. Static assets are served with WhiteNoise.
6. Verify the public HTTPS deployment at [https://shoecare.onrender.com](https://shoecare.onrender.com), including role logins and the request workflow.

## Local setup

```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
```

Set `SECRET_KEY` and a PostgreSQL `DATABASE_URL` in `.env`, then run:

```bash
python manage.py migrate
python manage.py runserver
```

Public registration always creates a Customer account. Administrators can create staff accounts through Django administration at `/django-admin/`.

## Main routes

| URL | Access |
|---|---|
| `/register/`, `/login/` | Public |
| `/dashboard/` | Redirects to the logged-in user's role dashboard |
| `/services/` | Logged-in users |
| `/requests/` | Logged-in users; customers see only their own requests |
| `/requests/new/` | Customers |
| `/profile/`, `/profile/edit/` | Logged-in users; own profile only |
| `/django-admin/` | Administrators |

## Tests and CI

Run the Django checks and tests locally with:

```bash
python manage.py check
python manage.py test
```

GitHub Actions runs the Django system check and test suite on pushes and pull requests using PostgreSQL. It does not create or deploy a Supabase preview branch.
