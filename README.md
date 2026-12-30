# ReStitch — Flask + Supabase edition

This version replaces the original PHP/MySQL backend with **Python Flask + Supabase PostgreSQL**. The supplied CSS, JavaScript, logo, favicon, photos, and Sinhala/Tamil locale files are retained. The site pages and workflows are rendered through Flask/Jinja templates.

## Included workflows
- Tailor shops: register/login, publish/edit/pause fabric listings, receive maker requests, approve or reject requests.
- Makers: browse and request fabric, mark approved requests as collected, list and manage handmade products, process orders.
- Customers: browse handmade products and place/cancel pending orders.
- Admin: basic overview page (create an admin account by changing a user's role in Supabase SQL Editor).
- Language selector: English, Sinhala, Tamil. Locale JSON files are retained and applied to matching UI text.

## 1. Create the Supabase database
1. Sign in to [Supabase](https://supabase.com/) and create a new project.
2. Open **SQL Editor** in the Supabase dashboard.
3. Open `supabase_schema.sql` from this folder, copy all its contents, paste into SQL Editor, and click **Run**.
4. In **Project Settings → API**, copy the Project URL and the `service_role` secret. The service-role key is private; do not share it or put it in frontend JavaScript.

## 2. Configure the Flask project
1. Extract this ZIP to a folder, for example `D:\ReStitch-Flask-Supabase`.
2. Open that folder in VS Code.
3. Rename `.env.example` to `.env`.
4. Open `.env` and set the values:

```env
FLASK_SECRET_KEY=make-a-long-random-secret
SUPABASE_URL=https://YOUR-PROJECT.supabase.co
SUPABASE_SERVICE_ROLE_KEY=your-service-role-secret
```

## 3. Install and run on Windows
Open VS Code Terminal in the project folder and run:

```powershell
py -m venv .venv
.venv\Scripts\activate
py -m pip install -r requirements.txt
py app.py
```

Then open **http://127.0.0.1:5000/**.

Alternatively, double-click `run_windows.bat` after the `.env` file has been configured.

## 4. First test
1. Register one account with role **Tailor shop** and publish a fabric listing.
2. Register a second account with role **Maker** and send a request for that fabric.
3. Log back in as the tailor and approve the request.
4. Log in as the maker and mark it collected.
5. As the maker, publish a handmade product.
6. Register a **Customer** account and place an order.
7. Log in as the maker to accept, mark ready, and complete the order.

## 5. Create an administrator
After registering a user, run this in Supabase SQL Editor (replace the email):

```sql
update public.users set role = 'admin' where email = 'your-email@example.com';
```
Log out and log in again.

## Project structure
```text
ReStitch-Flask-Supabase/
├── app.py                  Flask routes and Supabase operations
├── templates/              Jinja HTML templates
├── static/                 Original CSS, JS, images, locale files, uploads
├── supabase_schema.sql     Supabase database schema
├── .env.example            Environment variable template
├── requirements.txt        Python dependencies
└── run_windows.bat         Windows run helper
```

## Important notes
- This is a local student-project setup. The Flask development server is not for production hosting.
- Supabase credentials are not included in this ZIP. You must add your own project URL and service-role key in `.env`.
- Uploaded images are stored in the local `static/uploads` folders. On a deployed host, use persistent storage or Supabase Storage.
- Existing MySQL data is **not automatically imported**. The original MySQL SQL file is retained separately in the source archive only; create the Supabase tables using `supabase_schema.sql` and re-register test users or migrate data separately.
- The original UI assets and visual layout styles are reused. PHP files are not executed; the application runs through Flask routes and Jinja templates.
