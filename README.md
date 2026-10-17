# SKEGE E-Commerce

A modern, full-featured footwear and apparel e-commerce web platform built with **Django 6**, **Python**, **Tailwind CSS**, and modern web technologies. SKEGE offers a seamless shopping experience for customers and a comprehensive management dashboard for administrators, complete with OTP-based authentication, an interactive cart and wishlist, Razorpay online payments, Cash on Delivery (COD), and an end-to-end order lifecycle tracking system.

---

## Table of Contents

- [Project Overview](#project-overview)
- [Key Features](#key-features)
  - [Customer Experience](#customer-experience)
  - [Order & Delivery Lifecycle](#order--delivery-lifecycle)
  - [Administrative Dashboard](#administrative-dashboard)
- [Technology Stack](#technology-stack)
- [Project Directory Structure](#project-directory-structure)
- [Installation and Setup](#installation-and-setup)
  - [Prerequisites](#prerequisites)
  - [Step-by-Step Local Setup](#step-by-step-local-setup)
- [Environment Variables](#environment-variables)
- [Main Application Routes](#main-application-routes)
- [Payment Integration & Security](#payment-integration--security)
- [Testing & Quality Assurance](#testing--quality-assurance)
- [Troubleshooting](#troubleshooting)
- [Future Enhancements Roadmap](#future-enhancements-roadmap)
- [License](#license)

---

## Project Overview

**SKEGE** is a specialized e-commerce web application engineered to deliver high-performance shopping experiences for footwear and apparel brands. Designed following the Django Model-View-Template (MVT) architectural pattern, the platform integrates dual authentication mechanisms (Email OTP and Twilio SMS OTP), customer profile management, multi-attribute product filtering, interactive shopping cart management, a wishlist system, and payment processing through Razorpay and Cash on Delivery.

A dedicated private **Admin Dashboard** provides staff and store administrators with operational metrics, revenue tracking, order search and filtering, and state-machine-driven delivery tracking from placement to fulfillment.

---

## Key Features

### Customer Experience
- **Storefront & Catalog Browsing**:
  - Responsive homepage with a hero banner, brand highlights, and recently added featured products.
  - Multi-criteria product catalog search filtering simultaneously across product titles, brand names, shoe sizes, and tag keywords (`/products/?q=...`).
  - Rich product detail views featuring image showcases, color variants, pricing, and dynamic shoe size selectors.
- **Dual OTP Customer Authentication**:
  - **Email Registration**: Registration triggers a 4-digit numeric OTP sent via SMTP to verify customer email addresses prior to account creation.
  - **Phone Number Login**: SMS-based passwordless OTP verification powered by the Twilio REST API.
  - **Standard Email/Username Login**: Flexible authentication supporting either registered email or username with password validation.
  - **Self-Service Password Reset**: Email OTP verification flow allowing customers to securely reset forgotten passwords.
  - **Session-Based Cart & Wishlist Initialization**: Automatically provisions individual customer cart and wishlist records upon registration.
- **Interactive Shopping Cart**:
  - Add products to the cart with selected shoe sizes and custom quantities.
  - Asynchronous AJAX cart updates with live badge counter updates in the navigation bar.
  - Real-time subtotal computation, flat-rate shipping calculation, and item removal.
- **Customer Wishlist**:
  - One-click wishlist toggle with immediate AJAX state updates.
  - Dedicated wishlist management view with item previews.
  - Direct "Move to Bag" functionality that transfers saved items into the active cart and removes them from the wishlist.
- **Saved Delivery Addresses & Profiles**:
  - Checkout form automatically pre-populates the customer's saved shipping address and contact telephone number.
  - Updating shipping details at checkout automatically synchronizes with the customer's profile for future orders.

### Order & Delivery Lifecycle
- **Dual Payment Methods**:
  - **Online Payment**: Integrated Razorpay modal supporting UPI, credit/debit cards, and Netbanking with cryptographic HMAC-SHA256 signature verification.
  - **Cash on Delivery (COD)**: Instant order confirmation with payment reconciliation handled upon physical delivery.
- **Customer Order Tracking & History**:
  - Order summary page displaying chronological past orders, itemized receipts, and order statuses.
  - Dedicated visual order tracking page (`/order/tracking/<id>/`) with status badges indicating the real-time fulfillment stage.
  - Strict customer-level data isolation preventing unauthorized access to other customers' orders.

### Administrative Dashboard
- **Protected Administrator Portal**:
  - Dedicated administrative entry point (`/admin-dashboard/login/`) restricted strictly to staff and superusers (`is_staff` or `is_superuser`).
  - Access controls preventing unauthorized customer access via HTTP 403 Forbidden responses.
- **Business Analytics & Metrics**:
  - Live Key Performance Indicators (KPIs): Total Orders, Pending Orders, Confirmed Orders, In-Processing Orders, Shipped/In-Transit Orders, Delivered Orders, and Cancelled Orders.
  - Revenue tracking calculating total earnings from verified paid orders and fulfilled shipping fees.
  - Total product count overview.
- **Order Management & Fulfillment**:
  - Search orders by Order ID, customer username, email address, phone number, or carrier tracking number.
  - Filter orders by delivery status and payment status (`paid` vs `unpaid`).
  - Server-side pagination handling 12 orders per page.
  - Controlled lifecycle transitions enforcing allowed state progressions (`PLACED` &rarr; `CONFIRMED` &rarr; `PROCESSING` &rarr; `SHIPPED` &rarr; `IN_TRANSIT` &rarr; `OUT_FOR_DELIVERY` &rarr; `DELIVERED`).
  - Assign courier carrier names and tracking numbers, automatically recording dispatch and delivery timestamps (`shipped_at`, `delivered_at`).
  - Automatic payment status fulfillment (`is_paid = True`) when a Cash on Delivery order is marked `DELIVERED`.
- **Django Built-in Administration**:
  - Full access to standard `/admin/` with custom `OrederModelAdmin` list displays, search fields, and date filters.

---

## Technology Stack

| Layer | Technology | Purpose |
| :--- | :--- | :--- |
| **Backend Framework** | [Django 6.1.2](https://www.djangoproject.com/) | High-level Python web framework enforcing MVT architecture |
| **Language** | [Python 3.14 / 3.10+](https://www.python.org/) | Core application programming language |
| **Database** | [SQLite 3](https://www.sqlite.org/) | Relational database (configurable for PostgreSQL/MySQL via settings) |
| **Frontend Styling** | [Tailwind CSS v4](https://tailwindcss.com/) (Browser Runtime CDN) | Modern utility-first CSS framework for responsive design |
| **Icons & Typography** | [Font Awesome 6.5.1](https://fontawesome.com/), [Remix Icon 4.2.0](https://remixicon.com/), Inter Font | Clean typography and iconography across customer and admin views |
| **Payment Gateway** | [Razorpay Python SDK 2.0.1](https://razorpay.com/) | Order creation, payment checkout modal, and HMAC signature verification |
| **SMS Communications** | [Twilio REST API SDK 9.11.2](https://www.twilio.com/) | Sending one-time verification passwords (OTP) via SMS |
| **Email Service** | Django Core SMTP (`django.core.mail`) | Transactional OTP verification and password reset dispatch |
| **Image Processing** | [Pillow 12.3.0](https://python-pillow.org/) | Handling image uploads for products and brand media |
| **WSGI / ASGI** | Django WSGI & ASGI | Standard Python web server interfaces |

---

## Project Directory Structure

```text
Main-Project/
├── .env.example              # Environment variables template with safe placeholders
├── .gitignore                # Production-grade Git ignore specifications
├── README.md                 # Complete project documentation
├── requirements.txt          # Root Python dependencies manifest
└── Ecommerce/                # Django project root directory
    ├── manage.py             # Django management CLI utility
    ├── requirements.txt      # Application dependencies manifest
    ├── Ecommerce/            # Main project configuration package
    │   ├── __init__.py
    │   ├── asgi.py           # ASGI configuration for async web servers
    │   ├── settings.py       # Application settings decoupled to environment variables
    │   ├── urls.py           # Master URL routing table
    │   └── wsgi.py           # WSGI configuration for production web servers
    ├── product_app/          # Products, Cart, Wishlist, Orders & Admin Dashboard
    │   ├── admin.py          # Django admin model registrations and OrederModelAdmin
    │   ├── apps.py           # Application configuration
    │   ├── forms.py          # Order checkout form with Tailwind styling
    │   ├── migrations/       # Database migrations (0001 to 0008)
    │   ├── models.py         # Category, Brand, Size, Tag, Product, Cart, Order & Wishlist models
    │   ├── templates/        # Customer storefront, checkout, tracking & admin dashboard templates
    │   ├── tests.py          # Application test cases
    │   └── views.py          # Class-based views for catalog, cart, checkout, payments & admin
    ├── user_app/             # Customer Authentication, Profiles & Account Management
    │   ├── admin.py          # CustomUserModel registration in Django admin
    │   ├── apps.py           # Application configuration
    │   ├── forms.py          # Registration, login, OTP verification & password reset forms
    │   ├── migrations/       # Database migrations (0001 to 0002)
    │   ├── models.py         # CustomUserModel extending AbstractUser
    │   ├── templates/        # Authentication templates (signup, login, OTP, reset, base layout)
    │   ├── tests.py          # Application test cases
    │   └── views.py          # Views for registration, email OTP, phone OTP & password reset
    └── StaticImage/          # Media directory for product and brand imagery
```

---

## Installation and Setup

Follow these step-by-step instructions to set up and run SKEGE E-Commerce on your local development machine.

### Prerequisites
- **Python**: Version 3.10, 3.11, 3.12, 3.13, or 3.14 installed.
- **Git**: Installed for version control.
- **Pip**: Python package manager.

### Step-by-Step Local Setup

#### 1. Clone the Repository
```bash
git clone <your-repository-url>
cd Main-Project
```

#### 2. Create and Activate a Virtual Environment
```bash
# macOS / Linux
python3 -m venv venv
source venv/bin/activate

# Windows (Command Prompt)
python -m venv venv
venv\Scripts\activate.bat

# Windows (PowerShell)
python -m venv venv
venv\Scripts\Activate.ps1
```

#### 3. Install Required Dependencies
Install the exact application dependencies from `requirements.txt`:
```bash
pip install -r requirements.txt
```

#### 4. Configure Environment Variables
Copy the provided `.env.example` file to create your local `.env` file:
```bash
cp .env.example .env
cp .env.example Ecommerce/.env
```
Open `.env` in your text editor and update the configuration variables with your local or test credentials (see [Environment Variables](#environment-variables)).

#### 5. Apply Database Migrations
Run Django migrations to initialize the database tables:
```bash
python Ecommerce/manage.py migrate
```

#### 6. Create an Administrator Superuser
Create a superuser account to access both the Django Admin (`/admin/`) and the Private Admin Dashboard (`/admin-dashboard/`):
```bash
python Ecommerce/manage.py createsuperuser
```
Follow the interactive prompts to provide a username, email, and password.

#### 7. Start the Development Server
Launch the Django local development server:
```bash
python Ecommerce/manage.py runserver
```

#### 8. Access the Application
Open your web browser and navigate to:
- **Storefront Home**: [http://127.0.0.1:8000/](http://127.0.0.1:8000/)
- **Product Catalog**: [http://127.0.0.1:8000/products/](http://127.0.0.1:8000/products/)
- **Private Admin Dashboard**: [http://127.0.0.1:8000/admin-dashboard/login/](http://127.0.0.1:8000/admin-dashboard/login/)
- **Django Admin Portal**: [http://127.0.0.1:8000/admin/](http://127.0.0.1:8000/admin/)

---

## Environment Variables

All sensitive credentials and environment-specific settings are decoupled from source code and loaded from environment variables or a local `.env` file.

| Variable Name | Required | Default Value | Description |
| :--- | :---: | :--- | :--- |
| `SECRET_KEY` | **Yes** | Dev placeholder | Unique Django cryptographic signing key. Must be set to a strong random key in production. |
| `DEBUG` | No | `True` | Enables Django debug mode. Set to `False` in production. |
| `ALLOWED_HOSTS` | No | `*` | Comma-delimited list of hostnames/domains permitted to serve the application. |
| `EMAIL_BACKEND` | No | `django.core.mail.backends.smtp.EmailBackend` | Django mail backend class. |
| `EMAIL_HOST` | No | `smtp.gmail.com` | SMTP host for outgoing emails. |
| `EMAIL_PORT` | No | `587` | SMTP port (typically `587` for TLS). |
| `EMAIL_USE_TLS` | No | `True` | Enable TLS encryption for SMTP communication. |
| `EMAIL_HOST_USER` | Conditional | `""` | Sender email address for OTP and password reset emails. |
| `EMAIL_HOST_PASSWORD` | Conditional | `""` | App-specific password or SMTP credential. |
| `TWILIO_ACCOUNT_SID` | Conditional | `""` | Twilio Account SID for sending SMS verification OTPs. |
| `TWILIO_AUTH_TOKEN` | Conditional | `""` | Twilio Auth Token for API authentication. |
| `TWILIO_PHONE_NUMBER` | Conditional | `+15072600494` | Authorized Twilio sender telephone number. |
| `TWILIO_RECOVERY_CODE` | No | `""` | Twilio master recovery code for emergency account restoration. |
| `RAZORPAY_KEY_ID` | Conditional | `""` | Razorpay public key ID (`rzp_test_...` or `rzp_live_...`). |
| `RAZORPAY_KEY_SECRET` | Conditional | `""` | Razorpay private API secret key for HMAC signature verification. |

> **Security Note**: Never commit `.env` files containing real secrets to Git. Always use `.env.example` as a template for public distribution.

---

## Main Application Routes

All routes have been verified directly against `Ecommerce/Ecommerce/urls.py`:

### Customer Storefront & Account Routes
| URL Pattern | View Name | View Class | Description |
| :--- | :--- | :--- | :--- |
| `/` or `/home` | `home` | `Base` | Homepage showcasing hero banner, brand index, and featured products |
| `/products/` | `list` | `ProductList` | Product catalog with multi-field search (title, brand, size, tag) |
| `/detail/<int:pk>` | `detail` | `ProductDetailView` | Product detail view with size options, image, and bag actions |
| `/signup` | `signup` | `Userregistration` | Customer registration initiating email OTP verification |
| `/otpverify` | `otp` | `OtpVerify` | OTP code verification for account creation and phone login |
| `/login/` | `login` | `Loginuser` | Customer login via email or username with password |
| `/logout/` | `logout` | `Logoutview` | Customer session logout |
| `/phone/` | `phone` | `Phone_number` | Passwordless login via Twilio SMS OTP |
| `/forget/` | `forget` | `ForgetView` | Password reset request initiating email OTP |
| `/otp/` | `otpc` | `OtpChk` | OTP code verification for password reset |
| `/reset/` | `reset` | `ResetView` | Set and confirm new account password |

### Shopping Bag, Wishlist & Checkout Routes
| URL Pattern | View Name | View Class | Description |
| :--- | :--- | :--- | :--- |
| `/addtocart/<int:pk>` | `Addtocart` | `Add_to_cart` | Add product to shopping bag with selected size & quantity (AJAX/POST) |
| `/cartSum/` | `cartsum` | `Cart_sumView` | Shopping bag overview, line item totals, and shipping summary |
| `/remove/<int:pk>` | `RemoveItem` | `RemoveView` | Remove line item from shopping bag |
| `/wishlist/` | `wishlist` | `WishlistView` | Customer wishlist view displaying saved products |
| `/wishlist/<int:pk>` | `wish` | `WishlistaddView` | Toggle product in/out of customer wishlist (AJAX/POST) |
| `/wishlist/remove/<int:pk>` | `remove_wishlist` | `WishlistRemoveView` | Remove item from customer wishlist |
| `/wishlist/move-to-cart/<int:pk>` | `move_to_cart` | `WishlistMoveToCartView` | Transfer wishlist item into shopping cart and remove from wishlist |
| `/order/` | `order` | `OrderView` | Checkout page with pre-populated address/phone & payment choice |
| `/store/payment_success/` | `done` | `PaymentS` | Razorpay payment success endpoint and cryptographic verification |
| `/ordersummery/` | `ordersummery` | `Oder_Summery` | Customer chronological order history and item receipts |
| `/order/tracking/<int:pk>/` | `order_tracking` | `CustomerOrderDetailView` | Customer visual delivery tracker with timeline status badges |

### Administrative Portal Routes
| URL Pattern | View Name | View Class | Description |
| :--- | :--- | :--- | :--- |
| `/admin-dashboard/login/` | `admin_login` | `AdminLoginView` | Staff & Superuser dedicated login view |
| `/admin-dashboard/logout/` | `admin_logout` | `AdminLogoutView` | Staff & Superuser logout view |
| `/admin-dashboard/` | `admin_dashboard` | `AdminDashboardView` | Admin dashboard with KPI metrics, revenue, search, filters & pagination |
| `/admin-dashboard/orders/<int:pk>/` | `admin_order_detail` | `AdminOrderDetailView` | Comprehensive order detail view for fulfillment staff |
| `/admin-dashboard/orders/<int:pk>/update-status/` | `admin_order_status_update` | `AdminOrderStatusUpdateView` | Enforce valid order status transitions, assign couriers, and set tracking numbers |
| `/admin/` | `admin:index` | `admin.site.urls` | Django built-in model administration interface |

---

## Payment Integration & Security

### 1. Razorpay Online Payment Flow
1. **Order Creation**: When a customer selects `ONLINE` payment at checkout, the backend initializes a client instance via `razorpay.Client(auth=(RAZORPAY_KEY_ID, RAZORPAY_KEY_SECRET))` and creates a server-side order with the total amount converted to paise (INR).
2. **Frontend Checkout Modal**: The client receives the generated `order_id` and opens the official Razorpay Checkout modal pre-filled with the customer's name, email, and phone number.
3. **Cryptographic Verification**: Upon payment authorization, the modal posts `razorpay_payment_id`, `razorpay_order_id`, and `razorpay_signature` to the `/store/payment_success/` endpoint.
4. **Signature Validation**: The backend invokes `client.utility.verify_payment_signature(...)` using HMAC-SHA256. Only if the cryptographic signature matches is `is_paid` updated to `True`, the order status progressed to `CONFIRMED`, and the shopping cart emptied.

### 2. Cash on Delivery (COD) Flow
- Orders selected as `COD` are created with `is_paid = False` and status `PLACED`.
- When store administrators fulfill the delivery and mark the order as `DELIVERED` through the Admin Dashboard, the system automatically transitions `is_paid = True` to reconcile payment receipt.

### 3. Application Security Measures
- **Environment Isolation**: API secrets, database passwords, SMTP credentials, and Twilio authentication tokens are completely isolated from source code.
- **CSRF Protection**: All form submissions and AJAX fetch requests include Django's `{% csrf_token %}` header.
- **Role-Based Access Control**: Administrative views are protected by the `admin_required` decorator and explicit `is_staff` / `is_superuser` validation, preventing unauthorized customer escalation.
- **Customer Isolation**: Customer order tracking endpoints enforce `customer=request.user` query isolation, ensuring users cannot view or manipulate other users' orders.
- **Strict State Machine**: Order status transitions follow `VALID_TRANSITIONS` to prevent invalid status jumps (e.g., cannot skip from `PLACED` to `DELIVERED` without dispatch).

---

## Testing & Quality Assurance

### Running Django System Checks
Verify system integrity, model relationships, and configuration without running tests:
```bash
python Ecommerce/manage.py check
```

### Running the Test Suite
Execute Django's automated test runner:
```bash
python Ecommerce/manage.py test product_app user_app
```

### Validating Database Migrations
Ensure there are no pending or unapplied model migrations:
```bash
python Ecommerce/manage.py showmigrations
```

---

## Troubleshooting

- **Twilio SMS Fails**:
  - Verify that `TWILIO_ACCOUNT_SID` and `TWILIO_AUTH_TOKEN` are valid.
  - If using a Twilio Trial account, ensure destination numbers are verified in your Twilio Console.
  - In `DEBUG` mode, generated OTPs are printed to the console log for testing convenience.
- **Gmail SMTP Authentication Errors**:
  - Ensure 2-Step Verification is enabled on your Google account.
  - Generate an **App Password** (16 characters) under Google Account Security settings and set it as `EMAIL_HOST_PASSWORD`. Regular Gmail passwords are rejected by Google SMTP.
- **Razorpay Signature Verification Fails**:
  - Verify that `RAZORPAY_KEY_ID` and `RAZORPAY_KEY_SECRET` match the active mode (Test vs. Live).
  - Ensure the currency is set to `INR` and the amount is passed in paise (`₹1 = 100 paise`).
- **Media Images Not Loading**:
  - Ensure `MEDIA_URL = '/media/'` and `MEDIA_ROOT = BASE_DIR` are configured in `settings.py`.
  - In local development, ensure `urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)` is included in `urls.py`.

---

## Future Enhancements Roadmap

- [ ] Automated unit and integration test coverage for checkout and payment flows.
- [ ] Production database migration configuration (PostgreSQL) with `dj-database-url`.
- [ ] AWS S3 / Cloudinary media storage integration for production media handling.
- [ ] Customer order cancellation and return request workflow.
- [ ] Promotional discount codes and coupon engine.
- [ ] Customer product reviews, ratings, and image attachments.

---

## License

This project is licensed under the MIT License — see the repository license details for terms.
