
from datetime import date
from decimal import Decimal

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from expenses.models import Expense
from budgets.models import MonthlyBudget
from budgets.services import get_budget_summary


class BudgetBoundaryTests(TestCase):

    @classmethod
    def setUpTestData(cls):
        cls.user = User.objects.create_user(
            username='boundary_student',
            password='Boundary@123'
        )

        cls.budget = MonthlyBudget.objects.create(
            user=cls.user,
            month=12,
            year=2026,
            amount_paise=500000
        )

    def test_budget_status_boundaries(self):
        cases = [
            (0, 'Safe', False),
            (349999, 'Safe', False),
            (350000, 'Caution', False),
            (449999, 'Caution', False),
            (450000, 'Warning', False),
            (499999, 'Warning', False),
            (500000, 'Budget fully used', False),
            (500001, 'Over budget', True)
        ]

        for amount_paise, status, exceeded in cases:
            with self.subTest(
                amount_paise=amount_paise,
                expected_status=status
            ):
                Expense.objects.filter(
                    user=self.user
                ).delete()

                if amount_paise > 0:
                    Expense.objects.create(
                        user=self.user,
                        title='Boundary Expense',
                        amount_paise=amount_paise,
                        category='Others',
                        expense_date=date(2026, 12, 1)
                    )

                summary = get_budget_summary(
                    self.user, 12, 2026
                )

                self.assertEqual(
                    summary['status'],
                    status
                )

                self.assertEqual(
                    summary['exceeded'],
                    exceeded
                )

    def test_budget_exceeded_by_one_paisa(self):
        Expense.objects.create(
            user=self.user,
            title='Monthly Spending',
            amount_paise=500001,
            category='Others',
            expense_date=date(2026, 12, 1)
        )

        summary = get_budget_summary(
            self.user, 12, 2026
        )

        self.assertEqual(
            summary['remaining'],
            Decimal('-0.01')
        )

        self.assertTrue(summary['exceeded'])

    def test_budget_update_recalculates_dashboard(self):
        Expense.objects.create(
            user=self.user,
            title='Monthly Shopping',
            amount_paise=400000,
            category='Shopping',
            expense_date=date(2026, 12, 1)
        )

        self.client.force_login(self.user)

        response = self.client.post(
            reverse('monthly_budget'),
            {
                'month': 12,
                'year': 2026,
                'amount': '3000.00'
            }
        )

        self.assertRedirects(
            response,
            reverse('monthly_budget') + '?month=12&year=2026'
        )

        response = self.client.get(
            reverse('dashboard'),
            {'month': 12, 'year': 2026}
        )

        summary = response.context['summary']
        budget = summary['budget_summary']

        self.assertEqual(
            budget['remaining'],
            Decimal('-1000.00')
        )

        self.assertTrue(budget['exceeded'])

        self.assertEqual(
            MonthlyBudget.objects.filter(
                user=self.user,
                month=12,
                year=2026
            ).count(),
            1
        )

    def test_budget_persists_after_logout_and_login(self):
        self.client.force_login(self.user)

        self.client.post(reverse('logout'))

        logged_in = self.client.login(
            username='boundary_student',
            password='Boundary@123'
        )

        self.assertTrue(logged_in)

        response = self.client.get(
            reverse('monthly_budget'),
            {'month': 12, 'year': 2026}
        )

        self.assertEqual(response.status_code, 200)

        self.assertEqual(
            response.context['summary']['budget'].amount,
            Decimal('5000.00')
        )

    def test_budget_year_isolation(self):
        MonthlyBudget.objects.create(
            user=self.user,
            month=12,
            year=2027,
            amount_paise=800000
        )

        summary_2026 = get_budget_summary(
            self.user, 12, 2026
        )

        summary_2027 = get_budget_summary(
            self.user, 12, 2027
        )

        self.assertEqual(
            summary_2026['budget'].amount,
            Decimal('5000.00')
        )

        self.assertEqual(
            summary_2027['budget'].amount,
            Decimal('8000.00')
        )
