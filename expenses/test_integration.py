
from datetime import date
from decimal import Decimal
import csv
from io import StringIO

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from budgets.models import MonthlyBudget
from expenses.models import Expense


class ExpenseIntegrationTests(TestCase):

    @classmethod
    def setUpTestData(cls):
        cls.user = User.objects.create_user(
            username='integration_student',
            password='Integration@123'
        )

        cls.other_user = User.objects.create_user(
            username='another_student',
            password='Integration@456'
        )

    def setUp(self):
        self.client.force_login(self.user)

        self.period = {
            'month': 12,
            'year': 2026
        }

    def create_expense(self, title, amount, category, day):
        response = self.client.post(
            reverse('add_expense'),
            {
                'title': title,
                'amount': amount,
                'category': category,
                'expense_date': f'2026-12-{day:02d}',
                'description': ''
            }
        )

        self.assertRedirects(
            response,
            reverse('expense_list') + '?month=12&year=2026'
        )

        return Expense.objects.get(
            user=self.user,
            title=title
        )

    def set_budget(self, amount):
        response = self.client.post(
            reverse('monthly_budget'),
            {
                'month': 12,
                'year': 2026,
                'amount': amount
            }
        )

        self.assertRedirects(
            response,
            reverse('monthly_budget') + '?month=12&year=2026'
        )

    def check_dashboard(self, spent, remaining, count, exceeded):
        response = self.client.get(
            reverse('dashboard'),
            self.period
        )

        self.assertEqual(response.status_code, 200)

        summary = response.context['summary']
        budget = summary['budget_summary']

        self.assertEqual(
            summary['total_spent'],
            Decimal(spent)
        )

        self.assertEqual(
            budget['remaining'],
            Decimal(remaining)
        )

        self.assertEqual(
            summary['total_expenses'],
            count
        )

        self.assertEqual(
            budget['exceeded'],
            exceeded
        )

        return summary

    def test_complete_business_scenario(self):
        self.set_budget('5000.00')

        lunch = self.create_expense(
            'Lunch', '250.00', 'Food', 1
        )

        self.create_expense(
            'Bus Pass', '800.00', 'Travel', 2
        )

        movie = self.create_expense(
            'Movie', '350.00', 'Entertainment', 3
        )

        self.create_expense(
            'Groceries', '1200.00', 'Food', 4
        )

        self.create_expense(
            'Internet', '700.00', 'Bills', 5
        )

        summary = self.check_dashboard(
            '3300.00', '1700.00', 5, False
        )

        self.assertEqual(
            summary['highest_categories'],
            ['Food']
        )

        category_amounts = {
            item['category']: item['amount']
            for item in summary['category_totals']
        }

        self.assertEqual(
            category_amounts,
            {
                'Food': Decimal('1450.00'),
                'Travel': Decimal('800.00'),
                'Shopping': Decimal('0.00'),
                'Bills': Decimal('700.00'),
                'Entertainment': Decimal('350.00'),
                'Others': Decimal('0.00')
            }
        )

        response = self.client.post(
            reverse('edit_expense', args=[lunch.pk]),
            {
                'title': 'Lunch',
                'amount': '300.00',
                'category': 'Food',
                'expense_date': '2026-12-01',
                'description': ''
            }
        )

        self.assertRedirects(
            response,
            reverse('expense_list') + '?month=12&year=2026'
        )

        self.check_dashboard(
            '3350.00', '1650.00', 5, False
        )

        response = self.client.post(
            reverse('delete_expense', args=[movie.pk])
        )

        self.assertRedirects(
            response,
            reverse('expense_list') + '?month=12&year=2026'
        )

        self.assertFalse(
            Expense.objects.filter(pk=movie.pk).exists()
        )

        self.check_dashboard(
            '3000.00', '2000.00', 4, False
        )

        self.create_expense(
            'Shopping', '3000.00', 'Shopping', 6
        )

        summary = self.check_dashboard(
            '6000.00', '-1000.00', 5, True
        )

        self.assertEqual(
            summary['budget_summary']['utilization'],
            Decimal('120')
        )

        self.assertEqual(
            summary['highest_categories'],
            ['Shopping']
        )

        response = self.client.get(
            reverse('dashboard'),
            self.period
        )

        self.assertContains(
            response,
            'Warning: You have exceeded your monthly budget.'
        )

    def test_expense_persists_after_logout_and_login(self):
        expense = self.create_expense(
            'Notebook', '150.50', 'Shopping', 1
        )

        response = self.client.post(reverse('logout'))
        self.assertEqual(response.status_code, 302)

        response = self.client.get(reverse('dashboard'))
        self.assertEqual(response.status_code, 302)

        logged_in = self.client.login(
            username='integration_student',
            password='Integration@123'
        )

        self.assertTrue(logged_in)

        expense.refresh_from_db()

        self.assertEqual(
            expense.amount,
            Decimal('150.50')
        )

        response = self.client.get(
            reverse('expense_list'),
            self.period
        )

        self.assertContains(response, 'Notebook')

    def test_edit_expense_to_another_month(self):
        expense = self.create_expense(
            'Internet', '700.00', 'Bills', 1
        )

        response = self.client.post(
            reverse('edit_expense', args=[expense.pk]),
            {
                'title': 'Internet',
                'amount': '700.00',
                'category': 'Bills',
                'expense_date': '2027-01-01',
                'description': ''
            }
        )

        self.assertRedirects(
            response,
            reverse('expense_list') + '?month=1&year=2027'
        )

        december = self.client.get(
            reverse('dashboard'),
            self.period
        )

        january = self.client.get(
            reverse('dashboard'),
            {'month': 1, 'year': 2027}
        )

        self.assertEqual(
            december.context['summary']['total_spent'],
            Decimal('0.00')
        )

        self.assertEqual(
            january.context['summary']['total_spent'],
            Decimal('700.00')
        )

    def test_user_isolation_across_application(self):
        self.set_budget('5000.00')

        self.create_expense(
            'My Lunch', '250.00', 'Food', 1
        )

        private_expense = Expense.objects.create(
            user=self.other_user,
            title='Private Transaction',
            amount_paise=900000,
            category='Shopping',
            expense_date=date(2026, 12, 1)
        )

        MonthlyBudget.objects.create(
            user=self.other_user,
            month=12,
            year=2026,
            amount_paise=1000000
        )

        self.check_dashboard(
            '250.00', '4750.00', 1, False
        )

        response = self.client.get(
            reverse('expense_list'),
            self.period
        )

        self.assertNotContains(
            response,
            'Private Transaction'
        )

        response = self.client.get(
            reverse('export_expenses'),
            self.period
        )

        self.assertEqual(response.status_code, 200)

        self.assertNotIn(
            'Private Transaction',
            response.content.decode('utf-8-sig')
        )

        response = self.client.post(
            reverse(
                'delete_expense',
                args=[private_expense.pk]
            )
        )

        self.assertEqual(response.status_code, 404)

        self.assertTrue(
            Expense.objects.filter(
                pk=private_expense.pk
            ).exists()
        )

        response = self.client.get(
            reverse(
                'edit_expense',
                args=[private_expense.pk]
            )
        )

        self.assertEqual(response.status_code, 404)

    def test_exact_decimal_calculation(self):
        self.set_budget('100.00')

        self.create_expense(
            'First Expense', '0.10', 'Others', 1
        )

        self.create_expense(
            'Second Expense', '0.20', 'Others', 2
        )

        self.check_dashboard(
            '0.30', '99.70', 2, False
        )

    def test_start_date_only_filter(self):
        self.create_expense(
            'Lunch', '250.00', 'Food', 1
        )

        self.create_expense(
            'Groceries', '500.00', 'Food', 5
        )

        response = self.client.get(
            reverse('expense_list'),
            {
                **self.period,
                'start_date': '2026-12-03'
            }
        )

        self.assertEqual(
            response.context['total_expenses'],
            1
        )

        self.assertEqual(
            response.context['total_amount'],
            Decimal('500.00')
        )

    def test_end_date_only_filter(self):
        self.create_expense(
            'Lunch', '250.00', 'Food', 1
        )

        self.create_expense(
            'Groceries', '500.00', 'Food', 5
        )

        response = self.client.get(
            reverse('expense_list'),
            {
                **self.period,
                'end_date': '2026-12-03'
            }
        )

        self.assertEqual(
            response.context['total_expenses'],
            1
        )

        self.assertEqual(
            response.context['total_amount'],
            Decimal('250.00')
        )

    def test_filtered_csv_matches_expense_list(self):
        self.create_expense(
            'Lunch', '250.00', 'Food', 1
        )

        self.create_expense(
            'Groceries', '500.00', 'Food', 2
        )

        self.create_expense(
            'Bus Pass', '800.00', 'Travel', 3
        )

        filters = {
            **self.period,
            'category': 'Food'
        }

        response = self.client.get(
            reverse('expense_list'),
            filters
        )

        expected_count = response.context['total_expenses']
        expected_amount = response.context['total_amount']

        response = self.client.get(
            reverse('export_expenses'),
            filters
        )

        self.assertEqual(response.status_code, 200)

        content = response.content.decode('utf-8-sig')
        rows = list(csv.DictReader(StringIO(content)))

        csv_total = sum(
            (Decimal(row['Amount (INR)']) for row in rows),
            Decimal('0.00')
        )

        self.assertEqual(len(rows), expected_count)
        self.assertEqual(csv_total, expected_amount)

        self.assertTrue(
            all(row['Category'] == 'Food' for row in rows)
        )

    def test_equal_amount_sorting_is_stable(self):
        first = self.create_expense(
            'First Lunch', '250.00', 'Food', 1
        )

        second = self.create_expense(
            'Second Lunch', '250.00', 'Food', 1
        )

        response = self.client.get(
            reverse('expense_list'),
            {
                **self.period,
                'sort': 'highest'
            }
        )

        ids = [
            expense.pk
            for expense in response.context['expenses']
        ]

        self.assertEqual(
            ids,
            [second.pk, first.pk]
        )

    def test_delete_confirmation_does_not_delete(self):
        expense = self.create_expense(
            'Notebook', '100.00', 'Shopping', 1
        )

        response = self.client.get(
            reverse('delete_expense', args=[expense.pk])
        )

        self.assertEqual(response.status_code, 200)

        self.assertTrue(
            Expense.objects.filter(pk=expense.pk).exists()
        )
