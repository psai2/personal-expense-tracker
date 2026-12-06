
# Personal Expense Tracker - Testing Report

## 1. Testing Environment

| Component | Details |
|---|---|
| Operating System | Windows |
| Python | 3.13 |
| Django | 5.2.20 |
| Database | SQLite |
| Testing Framework | Django TestCase |
| Test Date | December 6, 2026 |

## 2. Automated Test Results

| Test Group | Number of Tests | Result |
|---|---:|---|
| Existing application tests | 127 | Passed |
| Integration tests | 10 | Passed |
| Budget boundary tests | 5 | Passed |
| Total | 142 | Passed |

### Recorded Terminal Output

    System check identified no issues (0 silenced).
    Found 142 test(s).
    Creating test database for alias 'default'...

    Ran 142 tests in 77.977s

    OK
    Destroying test database for alias 'default'...
    No changes detected

### Summary

- Total tests: 142
- Passed: 142
- Failed: 0
- Pass rate: 100%
- Execution time: 77.977 seconds

The test runner uses a separate test database.
Existing development records are not modified by these tests.

## 3. Functional Test Cases

| ID | Test Case | Expected Result | Actual Result | Status |
|---|---|---|---|---|
| TC01 | Register valid user | Account created | Account created | Pass |
| TC02 | Login with valid credentials | Authentication succeeds | Authentication succeeds | Pass |
| TC03 | Add valid expense | Expense saved | Expense saved | Pass |
| TC04 | Add zero or negative amount | Validation error | Validation error | Pass |
| TC05 | Add blank title | Validation error | Validation error | Pass |
| TC06 | Edit existing expense | Record updated | Record updated | Pass |
| TC07 | Delete expense | Record removed | Record removed | Pass |
| TC08 | Duplicate expense | Confirmation displayed | Confirmation displayed | Pass |
| TC09 | Confirm duplicate | Expense saved | Expense saved | Pass |
| TC10 | Set monthly budget | Budget created | Budget created | Pass |
| TC11 | Update monthly budget | Existing budget updated | Existing budget updated | Pass |
| TC12 | Exceed budget | Warning displayed | Warning displayed | Pass |
| TC13 | Filter Food expenses | Matching records returned | Matching records returned | Pass |
| TC14 | Invalid date range | Validation error | Validation error | Pass |
| TC15 | Export filtered CSV | Matching data exported | Matching data exported | Pass |
| TC16 | Access another user's expense | Access denied | HTTP 404 | Pass |
| TC17 | Access protected page without login | Redirect to login | HTTP 302 | Pass |
| TC18 | Decimal calculation | 0.10 + 0.20 = 0.30 | 0.30 | Pass |
| TC19 | Logout and login again | Saved records remain | Records retained | Pass |
| TC20 | Edit expense to another month | Monthly totals updated | Totals updated | Pass |

These results are based on the passing automated test suite.

## 4. End-to-End Business Scenario

Monthly budget: Rs. 5,000

### Initial Expenses

| Expense | Category | Amount |
|---|---|---:|
| Lunch | Food | 250 |
| Bus Pass | Travel | 800 |
| Movie | Entertainment | 350 |
| Groceries | Food | 1200 |
| Internet | Bills | 700 |

### Initial Category Summary

| Category | Expected Amount | Actual Amount | Result |
|---|---:|---:|---|
| Food | 1450 | 1450 | Pass |
| Travel | 800 | 800 | Pass |
| Shopping | 0 | 0 | Pass |
| Bills | 700 | 700 | Pass |
| Entertainment | 350 | 350 | Pass |
| Others | 0 | 0 | Pass |

Highest spending category: Food.

### Sequential Operations

| Operation | Expected Spent | Actual Spent | Expected Remaining | Actual Remaining | Result |
|---|---:|---:|---:|---:|---|
| Add five expenses | 3300 | 3300 | 1700 | 1700 | Pass |
| Edit Lunch to 300 | 3350 | 3350 | 1650 | 1650 | Pass |
| Delete Movie | 3000 | 3000 | 2000 | 2000 | Pass |
| Add Shopping of 3000 | 6000 | 6000 | -1000 | -1000 | Pass |

Final expense count: 5

Final budget utilization: 120%

Final status: Over budget

Budget warning: Successfully displayed.

## 5. Budget Boundary Testing

Monthly budget: Rs. 5,000

| Spending | Expected Status | Actual Status | Result |
|---:|---|---|---|
| 0.00 | Safe | Safe | Pass |
| 3499.99 | Safe | Safe | Pass |
| 3500.00 | Caution | Caution | Pass |
| 4499.99 | Caution | Caution | Pass |
| 4500.00 | Warning | Warning | Pass |
| 4999.99 | Warning | Warning | Pass |
| 5000.00 | Budget fully used | Budget fully used | Pass |
| 5000.01 | Over budget | Over budget | Pass |

All eight boundary subtests passed.

## 6. Security Testing

| Test | Result |
|---|---|
| Authentication-protected pages | Pass |
| Unauthorized expense editing | Pass |
| Unauthorized expense deletion | Pass |
| Cross-user financial data isolation | Pass |
| CSRF protection | Pass |
| CSV formula injection mitigation | Pass |
| Expense ownership protection | Pass |

These are application-level security tests, not a
comprehensive production security audit.

## 7. Database Verification

Development database verification on December 6, 2026,
before adding another expense:

- Expense count: 4
- Total amount: 110000 paise (Rs. 1,100)
- December 2026 budget: Rs. 4,500
- January 2027 budget: Rs. 6,000

Existing development records remained available after
the automated test suite completed.


## 8. Manual Frontend Testing

| Component | Status |
|---|---|
| Desktop layout | Verified |
| Responsive mobile layout | Verified |
| Mobile sidebar opening | Verified |
| Light mode | Verified |
| Dark mode | Verified |
| Spending insights display | Verified |
| Expense filtering and sorting | Verified |
| CSV download request | Verified |
| Theme persistence after refresh | Pending confirmation |
| Mobile sidebar closing | Pending confirmation |
| Database persistence in fresh installation | Verified |
| Fresh clone installation | Verified |


## 9. Reproducing the Tests

Run the following commands from the project directory:

```bash
python manage.py check
python manage.py test --verbosity=1
python manage.py makemigrations --check --dry-run
```

## 10. Conclusion

All 142 automated tests passed successfully.

The tested functionality includes expense management,
budget management, financial calculations, filtering,
CSV export, authentication and user data isolation.

Final manual verification and fresh installation testing
are required before submission.

Production load testing and comprehensive security
auditing are outside the scope of this testing report.


## 11. Fresh Clone Installation Verification

Verification Date: December 6, 2026

The repository was cloned into a separate directory with
a newly created virtual environment and SQLite database.

| Verification | Result |
|---|---|
| Repository cloning | Pass |
| Virtual environment creation | Pass |
| Dependency installation | Pass |
| Database migrations | Pass |
| Django system check | Pass |
| Automated tests | 142/142 Passed |
| Pending migrations | None |
| Landing page | Pass |
| User registration | Pass |
| User login | Pass |
| Budget creation | Pass |
| Expense creation | Pass |
| Dashboard loading | Pass |
| Spending insights loading | Pass |

### Recorded Terminal Output

    Found 142 test(s).
    System check identified no issues (0 silenced).
    Ran 142 tests in 27.135s
    OK
    No changes detected

The application was successfully installed and executed
from a fresh GitHub clone without relying on the original
project database or virtual environment.



## 12. Database Persistence Verification

The development server was stopped and restarted
after creating an expense and setting a monthly budget
in the fresh installation.

| Metric | Value After Restart |
|---|---:|
| Expense count | 1 |
| Expense title | breakfast |
| Expense amount | Rs. 120 |
| Monthly budget | Rs. 6000 |
| Remaining budget (calculated) | Rs. 5880 |
| Budget utilization (calculated) | 2% |

### Recorded Database Output

    Expenses: [('breakfast', 12000)]
    Budgets: [(12, 2026, 600000)]

The stored expense and budget records were successfully
retrieved from the SQLite database after restarting
the development server.

Result: Passed.


## 13. Conclusion

All 142 automated tests passed successfully in both
the original development environment and the fresh
installation environment.

The tested functionality includes expense management,
budget management, financial calculations, filtering,
CSV export, authentication and user data isolation.

Fresh clone installation, dependency installation,
database migrations and database persistence were
successfully verified.

The application is suitable for local demonstration
and technical assessment based on the completed tests.

Theme persistence and mobile sidebar closing require
additional manual confirmation.

Production load testing and comprehensive security
auditing are outside the scope of this testing report.
