
from datetime import date
from decimal import Decimal

from django.contrib.auth.models import User
from django.db import IntegrityError, transaction
from django.test import TestCase

from .models import Expense, ExpenseCategory


class ExpenseModelTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username='expense_test_user'
        )

        self.expense = Expense.objects.create(
            user=self.user,
            title='Lunch',
            amount_paise=25000,
            category=ExpenseCategory.FOOD,
            expense_date=date(2026, 12, 1),
            description='College lunch'
        )

    def test_create_expense(self):
        self.assertEqual(Expense.objects.count(), 1)
        self.assertEqual(self.expense.title, 'Lunch')
        self.assertEqual(self.expense.amount_paise, 25000)
        self.assertEqual(self.expense.user, self.user)
        self.assertEqual(self.expense.category, 'Food')
        self.assertIsNotNone(self.expense.created_at)
        self.assertIsNotNone(self.expense.updated_at)

    def test_amount_conversion(self):
        self.assertEqual(
            self.expense.amount,
            Decimal('250.00')
        )

        self.assertIsInstance(
            self.expense.amount,
            Decimal
        )

    def test_string_representation(self):
        self.assertEqual(str(self.expense), 'Lunch')

    def test_default_ordering(self):
        Expense.objects.create(
            user=self.user,
            title='Bus Pass',
            amount_paise=80000,
            category=ExpenseCategory.TRAVEL,
            expense_date=date(2026, 12, 2)
        )

        titles = list(
            Expense.objects.values_list('title', flat=True)
        )

        self.assertEqual(titles, ['Bus Pass', 'Lunch'])

    def test_same_date_ordering(self):
        Expense.objects.create(
            user=self.user,
            title='Dinner',
            amount_paise=15000,
            category=ExpenseCategory.FOOD,
            expense_date=date(2026, 12, 1)
        )

        titles = list(
            Expense.objects.values_list('title', flat=True)
        )

        self.assertEqual(titles, ['Dinner', 'Lunch'])

    def test_update_expense(self):
        self.expense.amount_paise = 30000
        self.expense.save()
        self.expense.refresh_from_db()

        self.assertEqual(
            self.expense.amount,
            Decimal('300.00')
        )

        self.assertEqual(Expense.objects.count(), 1)

    def test_delete_expense(self):
        expense_id = self.expense.id

        self.expense.delete()

        self.assertFalse(
            Expense.objects.filter(id=expense_id).exists()
        )

        self.assertTrue(
            User.objects.filter(id=self.user.id).exists()
        )

    def test_zero_amount_rejected(self):
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                Expense.objects.create(
                    user=self.user,
                    title='Zero Amount',
                    amount_paise=0,
                    category=ExpenseCategory.FOOD,
                    expense_date=date(2026, 12, 1)
                )

    def test_negative_amount_rejected(self):
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                Expense.objects.create(
                    user=self.user,
                    title='Negative Amount',
                    amount_paise=-5000,
                    category=ExpenseCategory.FOOD,
                    expense_date=date(2026, 12, 1)
                )

    def test_invalid_category_rejected(self):
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                Expense.objects.create(
                    user=self.user,
                    title='Invalid Category',
                    amount_paise=10000,
                    category='Unknown',
                    expense_date=date(2026, 12, 1)
                )

    def test_empty_category_rejected(self):
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                Expense.objects.create(
                    user=self.user,
                    title='Empty Category',
                    amount_paise=10000,
                    category='',
                    expense_date=date(2026, 12, 1)
                )

    def test_minimum_valid_amount(self):
        expense = Expense.objects.create(
            user=self.user,
            title='Minimum Amount',
            amount_paise=1,
            category=ExpenseCategory.FOOD,
            expense_date=date(2026, 12, 1)
        )

        self.assertEqual(
            expense.amount,
            Decimal('0.01')
        )

    def test_cascade_deletion(self):
        user_id = self.user.id

        self.user.delete()

        self.assertFalse(
            Expense.objects.filter(user_id=user_id).exists()
        )

        self.assertFalse(
            User.objects.filter(id=user_id).exists()
        )
