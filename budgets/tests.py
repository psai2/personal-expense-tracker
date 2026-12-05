from decimal import Decimal
from django.contrib.auth.models import User
from django.db import IntegrityError, transaction
from django.test import TestCase

from .models import MonthlyBudget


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
