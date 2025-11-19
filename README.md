# Medicine Distributor Management System

A complete web-based medicine distribution management system built with Python Flask. This system connects medical stores with distributors, enabling efficient order management and inventory tracking.

# Medicine Distributor Management System (MDS)

Comprehensive Medicine Distributor Management System (MDS) — a web-based application built with Python Flask that connects medical stores, distributors, and administrators to simplify inventory management, order processing, tracking, and reporting for pharmaceutical distribution networks.

This README is a complete guide to the project: it contains a long-form introduction, architecture and requirement analysis, setup and deployment instructions (including Windows PowerShell commands), detailed explanation of system flow, diagrams (Mermaid) for ER/sequence/flowchart, file structure, and future roadmap. It is tailored so you can hand this repository to a new developer or deploy a working copy on a new machine.

## Table of Contents

1. Introduction (detailed)
2. Acknowledgment
3. Scope of the System
4. Requirement Analysis (functional & non-functional)
5. System Architecture & Technology Stack
6. Database Schema (ER Diagram)
7. File / Folder Structure
8. How to Set Up on a New Device (Windows)
9. Working of the System (detailed flows)
10. System Flow Diagrams (Mermaid)
11. Advantages and Limitations
12. Future Enhancements
13. Troubleshooting & FAQ
14. Contributing
15. License
16. ChangeLog

---

## 1. Introduction

This Medicine Distributor Management System (MDS) is designed to bridge the gap between medical stores (customers), medicine distributors, and system administrators. The primary aim of MDS is to provide a centralized platform where customers can place orders for medicines, distributors can manage stock and accept orders, and administrators can manage users, validate registrations, and oversee the entire operation.

The system is targeted at small to medium-sized distribution networks where multiple pharmacies and medical stores need a reliable and auditable channel to order medicines, monitor stock levels, and track deliveries. It supports user registration with business details (including GST where relevant), an approval workflow for customers, a search-able medicine catalog, shopping-cart and order placement features, admin dashboards for monitoring, and order lifecycle management (pending, accepted, dispatched, delivered, cancelled).

Key design goals:
- Simplicity: Low barrier to set-up using SQLite and Flask for rapid development and deployment.
- Auditability: Each order and order item is preserved with timestamps and status logs.
- Extensibility: Modular design allows swapping SQLite with PostgreSQL or MySQL for production.
- Security basics: Password hashing, session management, parameterized queries, and CSRF protection.

This introduction explains the rationale and the major capabilities of the project. It is followed by technical specifics and complete setup instructions so a developer or a system operator can get a working instance running quickly.

## 2. Acknowledgment

This project is inspired by common needs in pharmaceutical logistics and inventory automation. It was created to serve educational purposes and to provide a starter codebase for production-ready systems. Thanks to open-source tooling in the Python ecosystem (Flask, Jinja2, SQLite), front-end UI frameworks and contributors who provided templates and design guidance.

Special thanks to:
- Flask community and documentation
- Tailwind CSS for responsive UI ideas
- Open-source contributors for small utilities and snippets used in the project

If you re-use this project in production, please ensure compliance with local pharmaceutical regulations and data protection laws.

## 3. Scope of the System

In-scope:
- User roles: Administrators and Medical Store Customers
- Customer registration with approval workflow
- Medicine catalog browsing and search
- Shopping cart and order placement
- Order lifecycle management (accept, cancel, update status)
- Inventory management (CRUD for medicines)
- Simple reporting/dashboard for admin
- Basic authentication and session management

Out-of-scope (for initial release):
- Payment gateway and payment reconciliation
- Complex supply-chain multi-distributor routing and dynamic pricing
- Real-time courier integration (tracking APIs)
- Mobile native apps (only responsive web UI)
- Regulatory compliance automation (beyond recording GST and store details)

## 4. Requirement Analysis

Functional Requirements
- FR1: Customer registration with store details and GST.
- FR2: Admin approval or rejection for newly registered customers.
- FR3: Customers can browse and search medicines by name, category, manufacturer.
- FR4: Customers can add medicines to a cart, review, and place orders.
- FR5: Admin can view pending orders and accept/cancel them.
- FR6: Admin can manage medicines (Add, Edit, Delete, update stock quantity).
- FR7: Customers can view order history and track status changes.
- FR8: The system maintains order_items linking an order to purchased medicines and quantities.

Non-Functional Requirements
- NFR1: Must run on a modern workstation with Python 3.7+.
- NFR2: Must be easy to install (pip requirements and local SQLite DB).
- NFR3: Use secure password storage and basic session security.
- NFR4: Reasonable performance for a single-server deployment (hundreds of users per day).
- NFR5: Extensible design to swap DB engines without extensive app changes.

Acceptance Criteria
- The app boots locally and database is created automatically.
- Admin default account must be documented in README and usable for first login.
- Customer registration workflow should generate a pending record visible to admin.

Edge Cases & Considerations
- Concurrent stock updates: race conditions during high-frequency orders (current design uses SQLite; consider DB-level transactions for production).
- Partial order fulfillment: how to handle items out-of-stock at order time.
- Data validation: medicines must have price and stock fields validated on the server.

## 5. System Architecture & Technology Stack

High-level architecture:

- Client (Browser): HTML/CSS/JS (Tailwind for styling), Jinja templates rendered by Flask when needed.
- Backend Server: Flask application (app.py) handling routes, database access and session management.
- Database: SQLite (file database in `database/medicine_system.db`) for development ease. Contains tables for users, medicines, orders, order_items.
- Authentication: Flask-Login with Werkzeug password hashing.

Technology Stack:
- Python 3.7+ and Flask (3.x preferred)
- SQLite3 for a lightweight local database
- Jinja2 templates for server-side HTML rendering
- Tailwind CSS for styling
- Optional: Gunicorn or uWSGI for production deployments behind nginx

Security and deployment notes:
- Keep SECRET_KEY private and set via environment variables for production.
- Use HTTPS and set correct cookie flags (Secure, HttpOnly, SameSite) in production.
- Switch to a production-grade RDBMS for concurrency and scaling.

## 6. Database Schema (ER Diagram)

Below is a Mermaid ER diagram that models the main tables and relationships. You can render this in any Markdown viewer or online Mermaid live editor that supports mermaid diagrams.

```mermaid
erDiagram
    ADMIN ||--o{ ORDER : manages
    CUSTOMER ||--o{ ORDER : places
    ORDER ||--|{ ORDER_ITEM : contains
    MEDICINE ||--o{ ORDER_ITEM : stocked_as

    ADMIN {
      int id PK
      string email
      string password_hash
      datetime created_at
    }
    CUSTOMER {
      int id PK
      string store_name
      string email
      string phone
      string gst_number
      string address
      bool is_approved
      datetime created_at
    }
    MEDICINE {
      int id PK
      string name
      string category
      string manufacturer
      decimal price
      int stock_quantity
      string description
      datetime created_at
    }
    ORDER {
      int id PK
      int customer_id FK
      int admin_id FK
      decimal total_amount
      string status
      datetime created_at
      datetime updated_at
    }
    ORDER_ITEM {
      int id PK
      int order_id FK
      int medicine_id FK
      int quantity
      decimal price_at_purchase
    }
```

Notes:
- `ORDER.status` values: PENDING, ACCEPTED, DISPATCHED, DELIVERED, CANCELLED.
- `CUSTOMER.is_approved` should be set true only after admin confirmation.

## 7. File / Folder Structure

The repository layout is intentionally flat and easy to follow. Key files and directories:

```
MDS/
├── app.py                       # Flask application and route definitions
├── requirements.txt             # Python dependencies
├── README.md                    # This file (project documentation)
├── database/
│   └── medicine_system.db       # SQLite database file (created on run)
├── templates/                   # Jinja2 HTML templates
│   ├── index.html
│   ├── login.html
│   ├── register.html
│   ├── admin_dashboard.html
│   ├── admin_orders.html
│   ├── admin_medicines.html
│   ├── customer_dashboard.html
│   ├── customer_medicines.html
│   └── ...
├── src/                         # Front-end app (if present - React/Vite files)
├── static/                      # Static CSS/JS/Images
├── populate_demo_data.py        # Script to populate sample data
├── run.bat / run.sh             # Convenience scripts to start the app
└── templates/                   # HTML templates repeated for clarity

```

File purposes (short):
- `app.py`: central Flask app; routing and database interactions.
- `requirements.txt`: package pins; use `pip install -r requirements.txt`.
- `populate_demo_data.py`: optional helper to create sample customers and medicines to demo the app quickly.

## 8. How to Set Up on a New Device (Windows PowerShell)

Prerequisites
- Python 3.7+ installed and added to PATH.
- pip available (bundled with modern Python installers).
- Recommended: Create a virtual environment for the project.

Step-by-step (PowerShell commands):

1) Open PowerShell and change directory to the project folder:

```powershell
cd 'C:\Users\verif\AppData\Local\Programs\Python\Python310\MDS'
```

2) Create and activate a virtual environment (recommended):

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

If PowerShell prevents script execution, run as Admin once:

```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

3) Install dependencies:

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

4) Initialize (optional) demo data and start the server:

```powershell
python populate_demo_data.py  # optional: creates sample admin/customer/medicines
python app.py
```

5) Open the application in your browser:

Visit http://127.0.0.1:5000 or http://localhost:5000

Default admin user (demo):
- Email: admin@medidist.com
- Password: admin123

Notes:
- To run with a production WSGI server, consider `gunicorn` (Linux) or `waitress` (Windows).
- For Windows production use, `waitress` is suggested: `pip install waitress` and run via `waitress-serve --port=5000 app:app`.

## 9. Working of the System (Detailed)

Major components and responsibilities:

- Authentication & Authorization: Users login and session is stored. Admin routes are protected.
- Registration: A new customer registers. The record is set to `is_approved = False`. Admin receives a UI listing pending registrations and can approve or reject. On approval, the customer is notified and can login.
- Medicine Management: Admin creates medicine records with price, stock, and description. Customers only view medicines and cannot modify them.
- Cart & Orders: Customers add items to a session-backed cart (or in DB for persistent carts). When placing an order, the system creates an Order record, associated Order_Items, computes totals, and sets status to PENDING.
- Order Processing: Admin views PENDING orders and either ACCEPTS or CANCELS. On ACCEPT, stock quantities are decremented atomically (DB transaction recommended). Status updates are persisted and visible to the customer.
- Audit & History: Each order and its items remain in database for history and reports. Admin dashboard shows counts of orders by status and inventory alerts.

Transaction & Concurrency Notes:
- Using SQLite means concurrency is limited; in heavy-write scenarios switch to PostgreSQL/MySQL and use row-level locks or transactions to prevent race conditions on stock updates.

Edge behaviors:
- If an order is accepted but some items are out-of-stock, the admin can partially accept or adjust the order (not implemented in base). The simple current approach is to reject the order and ask the customer to reorder.

## 10. System Flow Diagrams (Mermaid)

Below are several diagrams to illustrate the system's workflows. You can render these in a Markdown viewer that supports Mermaid or paste them into the Mermaid Live Editor (https://mermaid.live).

1) High-level Flowchart

```mermaid
flowchart TD
    A[Customer visits site] --> B[Register or Login]
    B --> C{Is customer approved?}
    C -- No --> D[Show 'Pending Approval']
    C -- Yes --> E[Browse Catalogue]
    E --> F[Add to Cart]
    F --> G[Place Order]
    G --> H[Order created: PENDING]
    H --> I[Admin reviews orders]
    I --> J{Accept or Cancel}
    J -- Accept --> K[Update stock, set status ACCEPTED]
    J -- Cancel --> L[Set status CANCELLED]
    K --> M[Dispatch & Delivery flow]
    M --> N[Order delivered -> status DELIVERED]

```

2) Sequence Diagram for Order Placement

```mermaid
sequenceDiagram
    participant C as Customer
    participant B as Browser
    participant S as Server (Flask)
    participant DB as Database

    C->>B: Add items to cart
    B->>S: POST /cart/add
    S->>DB: Save/Update cart in session/DB
    S-->>B: 200 OK
    C->>B: Checkout -> Place Order
    B->>S: POST /order/create
    S->>DB: Insert Order, Insert OrderItems
    DB-->>S: OrderID
    S-->>B: 201 Created (OrderID)
    S->>Admin: Notify pending order (via admin UI)

```

3) ER and Component Diagram (already provided in Section 6)

## 11. Advantages and Limitations

Advantages:
- Fast to deploy and lightweight.
- Easy to understand and extend; single-file DB for development.
- Provides baseline security features like password hashing and session management.
- Clear separation between admin and customer responsibilities.

Limitations:
- SQLite is not a production-grade concurrent DB for many simultaneous writers.
- No built-in payment gateway or invoicing system.
- Limited logging/observability by default — add structured logging for production.
- No role-based access beyond Admin/Customer in base implementation.

Mitigations:
- Move to PostgreSQL and add transactional handling for stock updates.
- Integrate payment processor and invoice generation as an extension module.

## 12. Future Enhancements

Short-term:
- Add email notifications (on approval, order updates).
- Add exportable reports (CSV/PDF) for orders and inventory.
- Improve input validation & unit tests.

Mid-term:
- Move persistent carts to database per-user.
- Add role-based access control (RBAC) and multi-admin levels.
- Integrate third-party inventory synchronization and courier APIs.

Long-term:
- Multi-tenant architecture for multiple distributors.
- Real-time notifications (WebSocket) for order and stock updates.
- Mobile applications (iOS/Android) or PWA support.

## 13. Troubleshooting & FAQ

Q: The app fails to start with "database locked" errors.
A: SQLite locks when concurrent writers exist. For local testing, ensure only one process writes at a time. For multi-user deployments, switch to PostgreSQL or MySQL.

Q: I changed SECRET_KEY but sessions still behave oddly.
A: Browser cookies may retain old sessions. Clear cookies for localhost and restart the app.

Q: How do I change the default admin password?
A: Use `populate_demo_data.py` or open a Python shell: import app, then update the admin password hash. Alternatively, write an admin-reset route secured by a token.

Q: Where are logs written?
A: By default, Flask prints to stdout. For production, configure `logging` module to write to files or external services.

## 14. Contributing

Contributions are welcome. Recommended flow:

1. Fork the repository
2. Create a feature branch: `git checkout -b feat/your-feature`
3. Add tests and run them locally
4. Create a PR with a clear description and change set

Please keep PRs small and focused. Add any dependent migrations or new requirements in `requirements.txt`.

## 15. License

This project is provided for educational and commercial use. Please include attribution if you redistribute or reuse the codebase.

## 16. Changelog

- v1.0.0 - Initial baseline with registration, catalog, cart, orders, basic admin dashboard.

---

## Appendix: Useful Commands & Scripts

- Install dependencies:

```powershell
pip install -r requirements.txt
```

- Start development server:

```powershell
python app.py
```

- Reset database (remove DB file and restart):

```powershell
Remove-Item -Path .\database\medicine_system.db
python app.py
```

---

If you need additional diagrams (PNG/SVG exports), I can generate high-resolution Mermaid diagrams or provide PlantUML/Graphviz source files. I can also expand any section (for example, give a complete API reference extracted from the current `app.py`) if you want a README tied precisely to current code-level routes.

Thank you for using and improving the Medicine Distributor Management System. Please open an issue or request specific enhancements and I will help implement them.
