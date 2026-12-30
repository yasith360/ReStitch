# ReStitch — Phase-by-phase project guide

## Phase 1 — Plan the problem and users

Tailor shops often have small fabric pieces that are too small for their normal orders. Local makers may be able to use those pieces for bags, accessories, and home-decor items. ReStitch records the material and quantity and connects the two groups.

**Users:** tailor shops, makers, customers, and one administrator.

## Phase 2 — Create the database

Import `database/restitch.sql` in phpMyAdmin. It creates these main tables:

- `users` — account details and user role.
- `fabric_listings` — scrap details posted by tailor shops.
- `fabric_requests` — maker requests and their approval/collection status.
- `products` — upcycled items listed by makers.
- `product_orders` — customer orders and the order-status flow.

The table relationships are shown in `ER_DIAGRAM.md`.

## Phase 3 — Build the website frame and account system

- `includes/header.php` and `includes/footer.php` provide the shared navigation and layout.
- `set_language.php`, `includes/i18n.php`, and `locales/si.json` / `locales/ta.json` provide an easy English, Sinhala, and Tamil language switch that stays active between pages.
- `assets/css/style.css` styles the pages; Bootstrap provides responsive layout and form components.
- `assets/js/app.js` provides image preview and confirmation dialogs.
- `assets/img/` contains the custom logo, favicon, and fabric/product photos.
- `assets/css/style.css` applies the ReStitch colors and responsive layout across all pages.
- `register.php`, `login.php`, and `logout.php` manage accounts and sessions.
- `includes/functions.php` contains shared login, role, escaping, CSRF, upload, and display helpers.

## Phase 4 — Share and request fabric scraps

- `fabric_form.php` lets tailor shops create and edit listings.
- `fabrics.php` searches active fabric listings.
- `fabric.php` displays one listing and lets a maker request pieces.
- `fabric_request_action.php` creates requests and handles approve, decline, and collection actions.
- `fabric_requests.php` shows incoming requests to tailor shops and sent requests to makers.

When a tailor approves a request, the system checks stock and reduces the remaining piece count. The database transaction prevents two approvals from using the same remaining pieces.

## Phase 5 — List handmade products and manage orders

- `product_form.php`, `products.php`, and `product.php` manage product listings and the product catalogue.
- `product_order.php` places an order and reserves available stock.
- `orders.php` shows purchases and (for makers) sales.
- `order_action.php` changes order status: pending → accepted → ready → completed. A buyer can cancel a pending order, which returns the reserved quantity to product stock.

No online payment is included. Users arrange payment and product pickup directly.

## Phase 6 — Dashboard, administration, and final setup

- `dashboard.php` shows role-specific counts and quick links.
- `admin.php` shows site totals and a user list.
- `config/database.php` contains local MySQL connection settings.
- `README.md` explains how to import the database, start the local site, and demonstrate a complete user journey.

## Common setup problems

- **Database connection error:** start MySQL in XAMPP, import the SQL file, and check `config/database.php`.
- **404 page:** confirm the folder is named `restitch` inside `C:\\xampp\\htdocs\\` and use `http://localhost/restitch/`.
- **Image upload error:** check that the upload folders are writable and the image is JPG, PNG, or WebP under 4 MB. In XAMPP, check `upload_max_filesize` and `post_max_size` in `php.ini` if larger uploads are needed.
- **Bootstrap styles missing:** connect to the internet so the Bootstrap CDN can load.
