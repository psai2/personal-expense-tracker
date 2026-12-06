from decimal import Decimal
from django.contrib.auth.models import User
from django.db import IntegrityError, transaction
from django.test import TestCase
from datetime import date
from django.urls import reverse
from django.test import Client
from expenses.models import Expense
from .services import get_budget_summary
from .models import MonthlyBudget

from .services import get_spending_insights


class MonthlyBudgetModelTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username='budget_test_user'
        )

        self.budget = MonthlyBudget.objects.create(
            user=self.user,
            month=12,
            year=2026,
            amount_paise=500000
        )

    def test_create_budget(self):
        self.assertEqual(MonthlyBudget.objects.count(), 1)
        self.assertEqual(self.budget.user, self.user)
        self.assertEqual(self.budget.month, 12)
        self.assertEqual(self.budget.year, 2026)
        self.assertEqual(self.budget.amount_paise, 500000)

    def test_amount_conversion(self):
        self.assertEqual(
            self.budget.amount,
            Decimal('5000.00')
        )

        self.assertIsInstance(
            self.budget.amount,
            Decimal
        )

    def test_string_representation(self):
        self.assertEqual(
            str(self.budget),
            'budget_test_user - 12/2026'
        )

    def test_default_ordering(self):
        MonthlyBudget.objects.create(
            user=self.user,
            month=1,
            year=2027,
            amount_paise=600000
        )

        MonthlyBudget.objects.create(
            user=self.user,
            month=11,
            year=2026,
            amount_paise=400000
        )

        months = list(
            MonthlyBudget.objects.values_list(
                'year', 'month'
            )
        )

        self.assertEqual(
            months,
            [(2027, 1), (2026, 12), (2026, 11)]
        )

    def test_update_budget(self):
        self.budget.amount_paise = 450000
        self.budget.save()
        self.budget.refresh_from_db()

        self.assertEqual(
            self.budget.amount,
            Decimal('4500.00')
        )

        self.assertEqual(MonthlyBudget.objects.count(), 1)

    def test_update_or_create_new_budget(self):
        budget, created = MonthlyBudget.objects.update_or_create(
            user=self.user,
            month=1,
            year=2027,
            defaults={'amount_paise': 600000}
        )

        self.assertTrue(created)
        self.assertEqual(budget.amount, Decimal('6000.00'))
        self.assertEqual(MonthlyBudget.objects.count(), 2)

    def test_update_or_create_existing_budget(self):
        budget, created = MonthlyBudget.objects.update_or_create(
            user=self.user,
            month=12,
            year=2026,
            defaults={'amount_paise': 450000}
        )

        self.assertFalse(created)
        self.assertEqual(budget.id, self.budget.id)
        self.assertEqual(budget.amount, Decimal('4500.00'))
        self.assertEqual(MonthlyBudget.objects.count(), 1)

    def test_zero_amount_rejected(self):
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                MonthlyBudget.objects.create(
                    user=self.user,
                    month=1,
                    year=2027,
                    amount_paise=0
                )

    def test_negative_amount_rejected(self):
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                MonthlyBudget.objects.create(
                    user=self.user,
                    month=1,
                    year=2027,
                    amount_paise=-50000
                )

    def test_month_zero_rejected(self):
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                MonthlyBudget.objects.create(
                    user=self.user,
                    month=0,
                    year=2026,
                    amount_paise=500000
                )

    def test_month_thirteen_rejected(self):
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                MonthlyBudget.objects.create(
                    user=self.user,
                    month=13,
                    year=2026,
                    amount_paise=500000
                )

    def test_year_below_minimum_rejected(self):
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                MonthlyBudget.objects.create(
                    user=self.user,
                    month=12,
                    year=1999,
                    amount_paise=500000
                )

    def test_year_above_maximum_rejected(self):
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                MonthlyBudget.objects.create(
                    user=self.user,
                    month=12,
                    year=2101,
                    amount_paise=500000
                )

    def test_duplicate_budget_rejected(self):
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                MonthlyBudget.objects.create(
                    user=self.user,
                    month=12,
                    year=2026,
                    amount_paise=800000
                )

    def test_different_users_same_month(self):
        second_user = User.objects.create_user(
            username='second_budget_user'
        )

        second_budget = MonthlyBudget.objects.create(
            user=second_user,
            month=12,
            year=2026,
            amount_paise=800000
        )

        self.assertEqual(MonthlyBudget.objects.count(), 2)

        self.assertEqual(
            self.budget.amount,
            Decimal('5000.00')
        )

        self.assertEqual(
            second_budget.amount,
            Decimal('8000.00')
        )

        self.assertEqual(
            self.user.monthlybudget_set.count(), 1
        )

        self.assertEqual(
            second_user.monthlybudget_set.count(), 1
        )

    def test_minimum_valid_boundaries(self):
        budget = MonthlyBudget.objects.create(
            user=self.user,
            month=1,
            year=2000,
            amount_paise=1
        )

        self.assertEqual(budget.month, 1)
        self.assertEqual(budget.year, 2000)
        self.assertEqual(budget.amount, Decimal('0.01'))

    def test_maximum_date_boundaries(self):
        budget = MonthlyBudget.objects.create(
            user=self.user,
            month=12,
            year=2100,
            amount_paise=500000
        )

        self.assertEqual(budget.month, 12)
        self.assertEqual(budget.year, 2100)
        self.assertEqual(budget.amount, Decimal('5000.00'))

    def test_cascade_deletion(self):
        user_id = self.user.id

        self.user.delete()

        self.assertFalse(
            MonthlyBudget.objects.filter(
                user_id=user_id
            ).exists()
        )

        self.assertFalse(
            User.objects.filter(id=user_id).exists()
        )

class MonthlyBudgetViewTests(TestCase):

    @classmethod
    def setUpTestData(cls):

        cls.user = User.objects.create_user(
            username='budget_student',
            password='TestPass@123'
        )

        cls.other_user = User.objects.create_user(
            username='other_budget_student',
            password='TestPass@123'
        )

        Expense.objects.create(
            user=cls.user,
            title='Groceries',
            amount_paise=110000,
            category='Food',
            expense_date=date(2026, 12, 1)
        )

    def setUp(self):

        self.client.force_login(self.user)

        self.url = reverse('monthly_budget')

        self.data = {
            'month': 12,
            'year': 2026,
            'amount': '4500.00'
        }

    def test_budget_page(self):
        response = self.client.get(
            self.url,
            {'month': 12, 'year': 2026}
        )

        self.assertEqual(response.status_code, 200)

        self.assertContains(
            response, 'No budget set for this month.'
        )

    def test_create_budget(self):

        response = self.client.post(self.url, self.data)

        self.assertRedirects(
            response,
            self.url + '?month=12&year=2026'
        )

        budget = MonthlyBudget.objects.get(user=self.user)

        self.assertEqual(budget.amount_paise, 450000)

    def test_update_budget(self):

        self.client.post(self.url, self.data)

        self.data['amount'] = '5000.00'

        self.client.post(self.url, self.data)

        budgets = MonthlyBudget.objects.filter(user=self.user)

        self.assertEqual(budgets.count(), 1)
        self.assertEqual(budgets.first().amount_paise, 500000)

    def test_budget_calculation(self):

        self.client.post(self.url, self.data)

        summary = get_budget_summary(self.user, 12, 2026)

        self.assertEqual(summary['spent'], Decimal('1100'))
        self.assertEqual(summary['remaining'], Decimal('3400'))
        self.assertEqual(summary['status'], 'Safe')

    def test_budget_exceeded(self):

        self.data['amount'] = '1000.00'

        response = self.client.post(
            self.url, self.data, follow=True
        )

        summary = get_budget_summary(self.user, 12, 2026)

        self.assertEqual(summary['remaining'], Decimal('-100'))
        self.assertEqual(summary['utilization'], Decimal('110'))
        self.assertTrue(summary['exceeded'])

        self.assertContains(
            response, 'You have exceeded your monthly budget.'
        )

    def test_budget_fully_used(self):

        self.data['amount'] = '1100.00'

        self.client.post(self.url, self.data)

        summary = get_budget_summary(self.user, 12, 2026)

        self.assertEqual(summary['remaining'], Decimal('0'))
        self.assertEqual(summary['status'], 'Budget fully used')
        self.assertFalse(summary['exceeded'])

    def test_invalid_amount(self):

        for amount in ['0', '-500', '100.999']:
            with self.subTest(amount=amount):

                self.data['amount'] = amount

                response = self.client.post(self.url, self.data)

                self.assertContains(response, 'errorlist')
                self.assertEqual(MonthlyBudget.objects.count(), 0)

    def test_invalid_month_and_year(self):

        for month, year in [(13, 2026), (12, 2101), (0, 2026)]:
            with self.subTest(month=month, year=year):

                self.data['month'] = month
                self.data['year'] = year

                response = self.client.post(self.url, self.data)

                self.assertContains(response, 'errorlist')
                self.assertEqual(MonthlyBudget.objects.count(), 0)

    def test_month_isolation(self):

        self.client.post(self.url, self.data)

        self.data['month'] = 1
        self.data['year'] = 2027

        self.client.post(self.url, self.data)

        summary = get_budget_summary(self.user, 1, 2027)

        self.assertEqual(summary['spent'], Decimal('0'))
        self.assertEqual(summary['remaining'], Decimal('4500'))
        self.assertEqual(MonthlyBudget.objects.count(), 2)

    def test_owner_isolation(self):

        self.client.post(self.url, self.data)

        self.client.force_login(self.other_user)

        self.data['amount'] = '8000.00'

        self.client.post(self.url, self.data)

        summary = get_budget_summary(self.other_user, 12, 2026)

        self.assertEqual(summary['spent'], Decimal('0'))
        self.assertEqual(summary['remaining'], Decimal('8000'))

        original = MonthlyBudget.objects.get(user=self.user)

        self.assertEqual(original.amount_paise, 450000)

    def test_budget_not_set(self):

        summary = get_budget_summary(self.user, 12, 2026)

        self.assertIsNone(summary['budget'])
        self.assertIsNone(summary['remaining'])
        self.assertIsNone(summary['utilization'])

    def test_anonymous_access(self):

        self.client.logout()

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 302)

    def test_csrf_protection(self):

        client = Client(enforce_csrf_checks=True)
        client.force_login(self.user)

        response = client.post(self.url, self.data)

        self.assertEqual(response.status_code, 403)
        self.assertEqual(MonthlyBudget.objects.count(), 0)

    def test_reduce_budget_below_spending(self):

        self.client.post(self.url, self.data)

        self.data['amount'] = '500.00'

        self.client.post(self.url, self.data)

        summary = get_budget_summary(self.user, 12, 2026)

        self.assertEqual(summary['remaining'], Decimal('-600'))
        self.assertTrue(summary['exceeded'])
        self.assertEqual(Expense.objects.count(), 1)


class SpendingInsightsTests(TestCase):

    @classmethod
    def setUpTestData(cls):

        cls.user = User.objects.create_user(
            username='insights_student',
            password='TestPass@123'
        )

        cls.other_user = User.objects.create_user(
            username='other_insights_student',
            password='TestPass@123'
        )

        cls.budget = MonthlyBudget.objects.create(
            user=cls.user,
            month=12,
            year=2026,
            amount_paise=450000
        )

        Expense.objects.create(
            user=cls.user,
            title='Monthly Expenses',
            amount_paise=110000,
            category='Food',
            expense_date=date(2026, 12, 1)
        )

    def setUp(self):

        self.client.force_login(self.user)

        self.today = date(2026, 12, 6)

    def get_insights(self):

        return get_spending_insights(
            self.user, 12, 2026, self.today
        )

    def test_remaining_days(self):

        insights = self.get_insights()

        self.assertEqual(insights['total_days'], 31)
        self.assertEqual(insights['elapsed_days'], 6)
        self.assertEqual(insights['remaining_days'], 25)

    def test_daily_allowance(self):

        insights = self.get_insights()

        self.assertEqual(
            insights['daily_allowance'],
            Decimal('136.00')
        )

    def test_projected_spending(self):

        insights = self.get_insights()

        self.assertEqual(
            insights['projected_spending'].quantize(
                Decimal('0.01')
            ),
            Decimal('5683.33')
        )

    def test_projected_excess(self):

        insights = self.get_insights()

        self.assertEqual(
            insights['projected_excess'].quantize(
                Decimal('0.01')
            ),
            Decimal('1183.33')
        )

    def test_spending_pace(self):

        insights = self.get_insights()

        self.assertEqual(
            insights['pace_status'],
            'Faster than planned'
        )

        self.assertEqual(
            insights['pace_difference'].quantize(
                Decimal('0.01')
            ),
            Decimal('5.09')
        )

    def test_slower_spending_pace(self):

        self.budget.amount_paise = 1000000
        self.budget.save()

        insights = self.get_insights()

        self.assertEqual(
            insights['pace_status'],
            'Slower than planned'
        )

        self.assertEqual(
            insights['projected_excess'],
            Decimal('0')
        )

    def test_budget_exceeded_allowance(self):

        self.budget.amount_paise = 100000
        self.budget.save()

        insights = self.get_insights()

        self.assertEqual(
            insights['daily_allowance'],
            Decimal('0')
        )

    def test_last_day_of_month(self):

        insights = get_spending_insights(
            self.user,
            12,
            2026,
            date(2026, 12, 31)
        )

        self.assertEqual(
            insights['remaining_days'], 0
        )

        self.assertEqual(
            insights['daily_allowance'],
            Decimal('0')
        )

        self.assertEqual(
            insights['projected_spending'],
            Decimal('1100')
        )

    def test_no_budget(self):

        self.budget.delete()

        insights = self.get_insights()

        self.assertIsNone(
            insights['daily_allowance']
        )

        self.assertIsNone(
            insights['projected_excess']
        )

        self.assertIsNotNone(
            insights['projected_spending']
        )

    def test_no_expenses(self):

        insights = get_spending_insights(
            self.other_user,
            12,
            2026,
            self.today
        )

        self.assertEqual(
            insights['projected_spending'],
            Decimal('0')
        )

    def test_non_current_month(self):

        for month, year in [(11, 2026), (1, 2027)]:

            with self.subTest(month=month, year=year):

                insights = get_spending_insights(
                    self.user, month, year, self.today
                )

                self.assertFalse(
                    insights['is_current_month']
                )

                self.assertIsNone(
                    insights['projected_spending']
                )

    def test_leap_year(self):

        insights = get_spending_insights(
            self.user,
            2,
            2028,
            date(2028, 2, 10)
        )

        self.assertEqual(
            insights['total_days'], 29
        )

        self.assertEqual(
            insights['remaining_days'], 19
        )

    def test_daily_allowance_rounding(self):

        self.budget.amount_paise = 120000
        self.budget.save()

        insights = get_spending_insights(
            self.user,
            12,
            2026,
            date(2026, 12, 25)
        )

        self.assertEqual(
            insights['daily_allowance'],
            Decimal('16.66')
        )

    def test_future_expense_excluded_from_forecast(self):

        Expense.objects.create(
            user=self.user,
            title='Future Expense',
            amount_paise=50000,
            category='Bills',
            expense_date=date(2026, 12, 20)
        )

        insights = self.get_insights()

        self.assertEqual(
            insights['projected_spending'].quantize(
                Decimal('0.01')
            ),
            Decimal('5683.33')
        )

        self.assertEqual(
            insights['daily_allowance'],
            Decimal('116.00')
        )

    def test_user_isolation(self):

        Expense.objects.create(
            user=self.other_user,
            title='Private Expense',
            amount_paise=900000,
            category='Shopping',
            expense_date=date(2026, 12, 1)
        )

        insights = self.get_insights()

        self.assertEqual(
            insights['daily_allowance'],
            Decimal('136.00')
        )

    def test_insights_page(self):

        response = self.client.get(
            reverse('spending_insights'),
            {'month': 12, 'year': 2026}
        )

        self.assertEqual(response.status_code, 200)

        self.assertContains(
            response, 'Spending Insights'
        )

    def test_anonymous_access(self):

        self.client.logout()

        response = self.client.get(
            reverse('spending_insights')
        )

        self.assertEqual(response.status_code, 302)
