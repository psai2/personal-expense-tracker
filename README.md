
# Personal Expense Tracker

A responsive web application that helps students and individuals
record daily expenses, manage monthly budgets, and understand
their spending habits.

## Project Overview

Managing everyday expenses manually can make it difficult to
understand spending patterns and maintain a monthly budget.

Personal Expense Tracker provides a centralized platform for
recording expenses, monitoring budgets, and making informed
spending decisions.

## Features

### User Authentication
- User registration and login
- Secure password hashing using Django authentication
- Session-based authentication
- User-specific financial records
- Secure logout

### Expense Management
- Add, view, edit and delete expenses
- Delete confirmation
- Duplicate expense detection with confirmation
- Six predefined expense categories
- Input validation
- Accurate monetary calculations

### Monthly Budget
- Set and update monthly budgets
- Calculate total spending and remaining budget
- Monitor budget utilization
- Display warnings when spending exceeds the budget

### Dashboard
- Monthly spending overview
- Total expense count
- Category-wise spending summary
- Highest spending category
- Recent transactions

### Spending Insights
- Remaining days in the current month
- Daily spending allowance
- Estimated monthly spending
- Spending pace comparison
- Estimated budget excess

### Search and Export
- Search by expense title or category
- Filter by category and date range
- Sort by date or amount
- Pagination
- Export filtered expenses as CSV

### User Interface
- Responsive desktop and mobile layouts
- Light and dark themes
- Persistent theme preference
- Category-specific icons
- Reusable Django templates

## Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python |
| Backend Framework | Django 5.2 LTS |
| Frontend | HTML, CSS, JavaScript |
| Template Engine | Django Templates |
| Database | SQLite |
| Database Access | Django ORM |
| Authentication | Django Authentication |
| Testing | Django TestCase |
| Version Control | Git and GitHub |

## System Architecture

The application follows Django's Model-View-Template
architecture.

    User / Browser
          |
          v
    Django URL Dispatcher
          |
          v
    Views and Authentication
          |
          v
    Forms and Business Logic
          |
          v
    Django ORM / Models
          |
          v
    SQLite Database

The views process requests, validate input, execute business
logic and render HTML templates.

## Project Structure

    personal_expense_tracker/
    |
    |-- accounts/
    |   |-- forms.py
    |   |-- views.py
    |   |-- urls.py
    |   |-- tests.py
    |
    |-- expenses/
    |   |-- models.py
    |   |-- forms.py
    |   |-- views.py
    |   |-- services.py
    |   |-- urls.py
    |   |-- admin.py
    |   |-- tests.py
    |   |-- test_integration.py
    |
    |-- budgets/
    |   |-- models.py
    |   |-- forms.py
    |   |-- views.py
    |   |-- services.py
    |   |-- urls.py
    |   |-- admin.py
    |   |-- tests.py
    |   |-- test_boundaries.py
    |
    |-- expense_tracker/
    |   |-- settings.py
    |   |-- urls.py
    |   |-- asgi.py
    |   |-- wsgi.py
    |
    |-- templates/
    |-- static/
    |   |-- css/
    |   |-- js/
    |
    |-- screenshots/
    |-- manage.py
    |-- requirements.txt
    |-- README.md
    |-- TESTING.md
    |-- .gitignore

## Installation and Setup

### Prerequisites

- Python 3.13 recommended
- Git
- Web browser

### Step 1: Clone the repository

```bash
git clone https://github.com/psai2/personal-expense-tracker.git
cd personal-expense-tracker
```

### Step 2: Create a virtual environment

```bash
python -m venv venv
```

Activate on Windows CMD:

```cmd
venv\Scripts\activate
```

Activate on Linux or macOS:

```bash
source venv/bin/activate
```

### Step 3: Install dependencies

```bash
python -m pip install -r requirements.txt
```

### Step 4: Apply database migrations

```bash
python manage.py migrate
```

### Step 5: Start the development server

```bash
python manage.py runserver
```

Open the application:

http://127.0.0.1:8000/

Create an account using the registration page to start
recording expenses.

### Optional: Create an administrator

```bash
python manage.py createsuperuser
```

Admin panel:

http://127.0.0.1:8000/admin/

## Database Design

### User

Django's built-in User model manages user authentication.

### Expense

Stores individual financial transactions.

- User reference
- Title
- Amount in paise
- Category
- Expense date
- Optional description
- Created timestamp
- Updated timestamp

### MonthlyBudget

Stores the monthly spending limit for each user.

- User reference
- Month
- Year
- Budget amount in paise

A unique database constraint prevents multiple budgets for
the same user, month and year.

### Relationships

    User (1) ---- (Many) Expense

    User (1) ---- (Many) MonthlyBudget

## Financial Calculations

All monetary values are stored as integer paise and converted
to Decimal values for calculations and display.

This avoids common floating-point precision problems.

Example:

    Rs. 250.50 = 25050 paise

    Rs. 0.10 + Rs. 0.20 = Rs. 0.30

### Total Spending

    Total Spending = Sum of expense amounts

### Remaining Budget

    Remaining Budget = Monthly Budget - Total Spending

### Budget Utilization

    Utilization = (Total Spending / Monthly Budget) * 100

### Daily Spending Allowance

    Daily Allowance = Remaining Budget / Remaining Days

The allowance is rounded down to two decimal places.
It becomes zero when the budget is exhausted or no days remain.

### Estimated Monthly Spending

    Daily Average = Spending through today / Elapsed Days

    Estimated Spending = Daily Average * Total Days in Month

The estimate assumes the current average spending rate
continues throughout the month.

### Spending Pace

    Month Completed = (Elapsed Days / Total Days) * 100

    Budget Used = (Spending through today / Monthly Budget) * 100

The application compares these percentages to determine
whether spending is faster or slower than planned.

## Budget Status Rules

| Budget Utilization | Status |
|---|---|
| Below 70% | Safe |
| 70% to below 90% | Caution |
| 90% to below 100% | Warning |
| Exactly 100% | Budget fully used |
| Above 100% | Over budget |

## Business Scenario

Monthly budget: Rs. 5,000

| Expense | Category | Amount |
|---|---|---:|
| Lunch | Food | 250 |
| Bus Pass | Travel | 800 |
| Movie | Entertainment | 350 |
| Groceries | Food | 1200 |
| Internet | Bills | 700 |
| Total | | 3300 |

Initial results:

- Total spending: Rs. 3,300
- Remaining budget: Rs. 1,700
- Expense count: 5
- Highest spending category: Food
- Budget utilization: 66%

After editing Lunch to Rs. 300, deleting Movie, and adding
a shopping expense of Rs. 3,000:

- Total spending: Rs. 6,000
- Remaining budget: Rs. -1,000
- Expense count: 5
- Budget utilization: 120%
- Budget status: Over budget

## Application Routes

| Route | Purpose |
|---|---|
| / | Home |
| /accounts/signup/ | Registration |
| /accounts/login/ | Login |
| /accounts/logout/ | Logout (POST) |
| /dashboard/ | Dashboard |
| /expenses/ | Expense list |
| /expenses/add/ | Add expense |
| /expenses/<id>/edit/ | Edit expense |
| /expenses/<id>/delete/ | Delete expense |
| /expenses/export/ | CSV export |
| /budgets/ | Monthly budget |
| /insights/ | Spending insights |
| /admin/ | Administration |

## Security and Validation

- Django password hashing
- Authentication-protected financial pages
- User ownership checks
- CSRF protection for forms
- Django ORM parameterized queries
- Django template autoescaping
- Positive expense and budget validation
- Database-level check constraints
- Duplicate expense confirmation
- CSV formula injection mitigation

## Testing

Run the complete automated test suite:

```bash
python manage.py test --verbosity=1
```

Latest recorded result:

- Total tests: 142
- Passed: 142
- Failed: 0

Testing includes authentication, database constraints,
expense management, budget calculations, spending insights,
filtering, CSV export, user isolation and integration tests.

See [TESTING.md](TESTING.md) for detailed results.

## Assumptions

- All monetary values use Indian Rupees.
- Expense categories are predefined.
- Each user can set one budget per month and year.
- Duplicate expenses are permitted after user confirmation.
- Reducing a budget below existing spending is permitted
  and produces an over-budget warning.
- Invalid month or year query parameters fall back to
  the current month.
- Date-range filters override the selected monthly period.
- Spending forecasts are available for the current month.
- Future-dated expenses are excluded from spending forecasts
  but included in the monthly budget totals.

## Challenges and Solutions

### Monetary Precision

Floating-point calculations can introduce rounding errors.

Solution: Store monetary values as integer paise and use
Decimal for calculations.

### Duplicate Transactions

Users may accidentally record the same expense twice.

Solution: Compare normalized titles, amounts and dates
within the same user's records and request confirmation.

### User Data Isolation

One user must not access another user's financial records.

Solution: Restrict financial queries and object lookups
to the authenticated user.

### Consistent Financial Reports

The expense list and CSV export must use the same filters.

Solution: Reuse the filtering logic through a shared service
function.

<!-- ## Screenshots

Application screenshots are available in the
[screenshots directory](screenshots/). -->

## Limitations

- SQLite is used for local development.
- The application is not deployed to a production server.
- Forecasts use simple mathematical estimates rather than
  machine learning.
- Categories are fixed.
- Production security auditing and load testing have not
  been performed.

## Future Improvements

- Custom expense categories
- Recurring expense management
- Multiple currency support
- PDF report generation
- Email budget notifications
- PostgreSQL database support
- Production deployment

## AI Assistance Disclosure

ChatGPT was used as a development and learning assistant
for project planning, code suggestions, debugging,
test-case preparation and documentation.

The application was implemented locally, and the automated
test suite was executed to verify its functionality.

## Author

Muni Sai Puttu

Computer Science and Engineering

GitHub: https://github.com/psai2
