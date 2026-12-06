from datetime import date
from decimal import Decimal
from django.test import Client
from django.urls import reverse
from django.contrib.auth.models import User
from django.db import IntegrityError, transaction
from django.test import TestCase
import csv
from io import StringIO
from budgets.models import MonthlyBudget
from .services import get_dashboard_summary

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

class ExpenseCRUDTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username='crud_student',
            password='TestPass@123'
        )

        self.other_user = User.objects.create_user(
            username='other_student',
            password='TestPass@123'
        )

        self.expense = Expense.objects.create(
            user=self.user,
            title='Lunch',
            amount_paise=30000,
            category='Food',
            expense_date=date(2026, 12, 1)
        )

        self.client.force_login(self.user)

        self.list_url = reverse('expense_list')
        self.add_url = reverse('add_expense')

        self.edit_url = reverse(
            'edit_expense',
            args=[self.expense.pk]
        )

        self.delete_url = reverse(
            'delete_expense',
            args=[self.expense.pk]
        )

        self.data = {
            'title': 'Bus Pass',
            'amount': '800.00',
            'category': 'Travel',
            'expense_date': '2026-12-01',
            'description': 'Monthly bus pass'
        }

    def test_expense_list(self):
        response = self.client.get(self.list_url, {'month': 12, 'year': 2026})

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Lunch')

    def test_expense_list_owner_isolation(self):
        Expense.objects.create(
            user=self.other_user,
            title='Private Expense',
            amount_paise=50000,
            category='Food',
            expense_date=date(2026, 12, 1)
        )

        response = self.client.get(self.list_url, {'month': 12, 'year': 2026})

        self.assertContains(response, 'Lunch')
        self.assertNotContains(response, 'Private Expense')

    def test_add_expense(self):
        response = self.client.post(
            self.add_url, self.data
        )

        self.assertRedirects(response, self.list_url + '?month=12&year=2026')

        expense = Expense.objects.get(title='Bus Pass')

        self.assertEqual(expense.amount_paise, 80000)
        self.assertEqual(expense.user, self.user)

    def test_amount_precision(self):
        self.data['amount'] = '99.99'

        self.client.post(self.add_url, self.data)

        expense = Expense.objects.get(title='Bus Pass')

        self.assertEqual(expense.amount_paise, 9999)

    def test_invalid_amount(self):
        for amount in ['0', '-50', '10.999']:
            with self.subTest(amount=amount):
                self.data['amount'] = amount

                response = self.client.post(
                    self.add_url, self.data
                )

                self.assertEqual(response.status_code, 200)
                self.assertContains(response, 'errorlist')
                self.assertEqual(Expense.objects.count(), 1)

    def test_blank_title(self):
        self.data['title'] = '   '

        response = self.client.post(
            self.add_url, self.data
        )

        self.assertContains(response, 'errorlist')
        self.assertEqual(Expense.objects.count(), 1)

    def test_invalid_date(self):
        self.data['expense_date'] = '2026-02-30'

        response = self.client.post(
            self.add_url, self.data
        )

        self.assertContains(response, 'errorlist')
        self.assertEqual(Expense.objects.count(), 1)

    def test_edit_expense(self):
        response = self.client.post(
            self.edit_url, self.data
        )

        self.assertRedirects(response, self.list_url + '?month=12&year=2026')

        self.expense.refresh_from_db()

        self.assertEqual(self.expense.title, 'Bus Pass')
        self.assertEqual(self.expense.amount_paise, 80000)
        self.assertEqual(self.expense.user, self.user)
        self.assertEqual(Expense.objects.count(), 1)

    def test_delete_confirmation(self):
        response = self.client.get(self.delete_url)

        self.assertEqual(response.status_code, 200)

        self.assertTrue(
            Expense.objects.filter(
                pk=self.expense.pk
            ).exists()
        )

    def test_delete_expense(self):
        response = self.client.post(self.delete_url)

        self.assertRedirects(response, self.list_url + '?month=12&year=2026')
        self.assertEqual(Expense.objects.count(), 0)

    def test_duplicate_warning(self):
        self.data.update({
            'title': '  LUNCH  ',
            'amount': '300.00',
            'category': 'Food'
        })

        response = self.client.post(
            self.add_url, self.data
        )

        self.assertContains(
            response, 'Possible duplicate expense'
        )

        self.assertEqual(Expense.objects.count(), 1)

    def test_confirm_duplicate(self):
        self.data.update({
            'title': 'Lunch',
            'amount': '300.00',
            'category': 'Food'
        })

        warning = self.client.post(
            self.add_url, self.data
        )

        self.assertContains(
            warning, 'Possible duplicate expense'
        )

        self.data['confirm_duplicate'] = 'yes'

        response = self.client.post(
            self.add_url, self.data
        )

        self.assertRedirects(response, self.list_url + '?month=12&year=2026')
        self.assertEqual(Expense.objects.count(), 2)

    def test_cancel_duplicate(self):
        self.data.update({
            'title': 'Lunch',
            'amount': '300.00',
            'category': 'Food'
        })

        self.client.post(self.add_url, self.data)
        self.client.get(self.list_url, {'month': 12, 'year': 2026})

        self.assertEqual(Expense.objects.count(), 1)

    def test_edit_self_exclusion(self):
        self.data.update({
            'title': 'Lunch',
            'amount': '300.00',
            'category': 'Food'
        })

        response = self.client.post(
            self.edit_url, self.data
        )

        self.assertRedirects(response, self.list_url + '?month=12&year=2026')
        self.assertEqual(Expense.objects.count(), 1)

    def test_duplicate_edit_confirmation(self):
        Expense.objects.create(
            user=self.user,
            title='Bus Pass',
            amount_paise=80000,
            category='Travel',
            expense_date=date(2026, 12, 1)
        )

        response = self.client.post(
            self.edit_url, self.data
        )

        self.assertContains(
            response, 'Possible duplicate expense'
        )

        self.expense.refresh_from_db()

        self.assertEqual(self.expense.amount_paise, 30000)

        self.data['confirm_duplicate'] = 'yes'

        response = self.client.post(
            self.edit_url, self.data
        )

        self.assertRedirects(response, self.list_url + '?month=12&year=2026')

        self.expense.refresh_from_db()

        self.assertEqual(self.expense.amount_paise, 80000)
        self.assertEqual(Expense.objects.count(), 2)

    def test_duplicate_different_owner(self):
        self.client.force_login(self.other_user)

        self.data.update({
            'title': 'Lunch',
            'amount': '300.00',
            'category': 'Food'
        })

        response = self.client.post(
            self.add_url, self.data
        )

        self.assertRedirects(response, self.list_url + '?month=12&year=2026')

        self.assertTrue(
            Expense.objects.filter(
                user=self.other_user,
                title='Lunch'
            ).exists()
        )

    def test_unauthorized_edit(self):
        self.client.force_login(self.other_user)

        response = self.client.get(self.edit_url)
        self.assertEqual(response.status_code, 404)

        response = self.client.post(
            self.edit_url, self.data
        )

        self.assertEqual(response.status_code, 404)

        self.expense.refresh_from_db()

        self.assertEqual(self.expense.title, 'Lunch')

    def test_unauthorized_delete(self):
        self.client.force_login(self.other_user)

        response = self.client.get(self.delete_url)
        self.assertEqual(response.status_code, 404)

        response = self.client.post(self.delete_url)
        self.assertEqual(response.status_code, 404)

        self.assertEqual(Expense.objects.count(), 1)

    def test_anonymous_access(self):
        self.client.logout()

        for url in [
            self.list_url,
            self.add_url,
            self.edit_url,
            self.delete_url
        ]:
            with self.subTest(url=url):
                response = self.client.get(url)

                self.assertEqual(response.status_code, 302)

    def test_csrf_protection(self):
        client = Client(enforce_csrf_checks=True)
        client.force_login(self.user)

        for url in [
            self.add_url,
            self.edit_url,
            self.delete_url
        ]:
            with self.subTest(url=url):
                response = client.post(url, self.data)

                self.assertEqual(response.status_code, 403)

        self.assertEqual(Expense.objects.count(), 1)

    def test_owner_cannot_be_changed(self):
        self.data['user'] = self.other_user.pk

        response = self.client.post(
            self.add_url, self.data
        )

        self.assertRedirects(response, self.list_url + '?month=12&year=2026')

        expense = Expense.objects.get(title='Bus Pass')

        self.assertEqual(expense.user, self.user)




class DashboardTests(TestCase):

    @classmethod
    def setUpTestData(cls):

        cls.user = User.objects.create_user(
            username='dashboard_student',
            password='TestPass@123'
        )

        cls.other_user = User.objects.create_user(
            username='other_dashboard_student',
            password='TestPass@123'
        )

        MonthlyBudget.objects.create(
            user=cls.user,
            month=12,
            year=2026,
            amount_paise=500000
        )

        records = [
            ('Lunch', 25000, 'Food', 1),
            ('Bus Pass', 80000, 'Travel', 2),
            ('Movie', 35000, 'Entertainment', 3),
            ('Groceries', 120000, 'Food', 4),
            ('Internet', 70000, 'Bills', 5)
        ]

        for title, amount, category, day in records:

            Expense.objects.create(
                user=cls.user,
                title=title,
                amount_paise=amount,
                category=category,
                expense_date=date(2026, 12, day)
            )

    def setUp(self):

        self.client.force_login(self.user)

        self.url = reverse('dashboard')

    def get_summary(self):

        return get_dashboard_summary(
            self.user, 12, 2026
        )

    def test_dashboard_page(self):

        response = self.client.get(
            self.url,
            {'month': 12, 'year': 2026}
        )

        self.assertEqual(response.status_code, 200)

        self.assertContains(
            response, 'dashboard_student'
        )

    def test_initial_business_scenario(self):

        summary = self.get_summary()

        self.assertEqual(
            summary['total_spent'],
            Decimal('3300')
        )

        self.assertEqual(
            summary['total_expenses'], 5
        )

        self.assertEqual(
            summary['budget_summary']['remaining'],
            Decimal('1700')
        )

        self.assertEqual(
            summary['budget_summary']['utilization'],
            Decimal('66')
        )

    def test_category_totals(self):

        summary = self.get_summary()

        categories = {
            item['category']: item['amount']
            for item in summary['category_totals']
        }

        expected = {
            'Food': Decimal('1450'),
            'Travel': Decimal('800'),
            'Entertainment': Decimal('350'),
            'Bills': Decimal('700'),
            'Shopping': Decimal('0'),
            'Others': Decimal('0')
        }

        self.assertEqual(categories, expected)

    def test_category_percentages(self):

        summary = self.get_summary()

        food = next(
            item
            for item in summary['category_totals']
            if item['category'] == 'Food'
        )

        self.assertEqual(
            food['percentage'].quantize(
                Decimal('0.01')
            ),
            Decimal('43.94')
        )

        self.assertEqual(food['count'], 2)

    def test_highest_category(self):

        summary = self.get_summary()

        self.assertEqual(
            summary['highest_categories'],
            ['Food']
        )

    def test_highest_category_tie(self):

        Expense.objects.create(
            user=self.user,
            title='Extra Travel',
            amount_paise=65000,
            category='Travel',
            expense_date=date(2026, 12, 6)
        )

        summary = self.get_summary()

        self.assertCountEqual(
            summary['highest_categories'],
            ['Food', 'Travel']
        )

    def test_edit_business_scenario(self):

        expense = Expense.objects.get(
            user=self.user,
            title='Lunch'
        )

        expense.amount_paise = 30000
        expense.save()

        summary = self.get_summary()

        self.assertEqual(
            summary['total_spent'],
            Decimal('3350')
        )

        self.assertEqual(
            summary['budget_summary']['remaining'],
            Decimal('1650')
        )

    def test_delete_business_scenario(self):

        Expense.objects.filter(
            user=self.user,
            title='Movie'
        ).delete()

        summary = self.get_summary()

        self.assertEqual(
            summary['total_spent'],
            Decimal('2950')
        )

        self.assertEqual(
            summary['total_expenses'], 4
        )

    def test_complete_business_scenario(self):

        lunch = Expense.objects.get(
            user=self.user,
            title='Lunch'
        )

        lunch.amount_paise = 30000
        lunch.save()

        Expense.objects.filter(
            user=self.user,
            title='Movie'
        ).delete()

        Expense.objects.create(
            user=self.user,
            title='Shopping',
            amount_paise=300000,
            category='Shopping',
            expense_date=date(2026, 12, 6)
        )

        summary = self.get_summary()

        self.assertEqual(
            summary['total_spent'],
            Decimal('6000')
        )

        self.assertEqual(
            summary['budget_summary']['remaining'],
            Decimal('-1000')
        )

        self.assertEqual(
            summary['budget_summary']['utilization'],
            Decimal('120')
        )

        self.assertTrue(
            summary['budget_summary']['exceeded']
        )

        self.assertEqual(
            summary['total_expenses'], 5
        )

    def test_recent_expenses(self):

        Expense.objects.create(
            user=self.user,
            title='New Expense',
            amount_paise=10000,
            category='Others',
            expense_date=date(2026, 12, 6)
        )

        summary = self.get_summary()

        recent = list(summary['recent_expenses'])

        self.assertEqual(len(recent), 5)
        self.assertEqual(recent[0].title, 'New Expense')

    def test_month_isolation(self):

        summary = get_dashboard_summary(
            self.user, 1, 2027
        )

        self.assertEqual(
            summary['total_spent'],
            Decimal('0')
        )

        self.assertEqual(
            summary['total_expenses'], 0
        )

        self.assertEqual(
            summary['highest_categories'], []
        )

    def test_user_isolation(self):

        Expense.objects.create(
            user=self.other_user,
            title='Private Expense',
            amount_paise=900000,
            category='Shopping',
            expense_date=date(2026, 12, 1)
        )

        summary = self.get_summary()

        self.assertEqual(
            summary['total_spent'],
            Decimal('3300')
        )

        self.assertEqual(
            summary['total_expenses'], 5
        )

    def test_empty_dashboard(self):

        summary = get_dashboard_summary(
            self.other_user, 12, 2026
        )

        self.assertEqual(
            summary['total_spent'],
            Decimal('0')
        )

        self.assertEqual(
            summary['highest_categories'], []
        )

        self.assertIsNone(
            summary['budget_summary']['budget']
        )

        for category in summary['category_totals']:

            self.assertEqual(
                category['percentage'],
                Decimal('0')
            )

    def test_anonymous_dashboard(self):

        self.client.logout()

        response = self.client.get(self.url)

        self.assertEqual(
            response.status_code, 302
        )


class ExpenseFilterTests(TestCase):

    @classmethod
    def setUpTestData(cls):

        cls.user = User.objects.create_user(
            username='filter_student',
            password='TestPass@123'
        )

        cls.other_user = User.objects.create_user(
            username='other_filter_student',
            password='TestPass@123'
        )

        records = [
            ('Lunch', 25000, 'Food', date(2026, 12, 1)),
            ('Bus Pass', 80000, 'Travel', date(2026, 12, 2)),
            ('Movie', 35000, 'Entertainment', date(2026, 12, 3)),
            ('Groceries', 120000, 'Food', date(2026, 12, 4)),
            ('Internet', 70000, 'Bills', date(2026, 12, 5)),
            ('January Lunch', 30000, 'Food', date(2027, 1, 1))
        ]

        for title, amount, category, expense_date in records:

            Expense.objects.create(
                user=cls.user,
                title=title,
                amount_paise=amount,
                category=category,
                expense_date=expense_date
            )

        Expense.objects.create(
            user=cls.other_user,
            title='Private Expense',
            amount_paise=900000,
            category='Food',
            expense_date=date(2026, 12, 1)
        )

    def setUp(self):

        self.client.force_login(self.user)

        self.url = reverse('expense_list')

        self.export_url = reverse('export_expenses')

    def get_expenses(self, **filters):

        params = {
            'month': 12,
            'year': 2026
        }

        params.update(filters)

        return self.client.get(self.url, params)

    def test_month_filter(self):

        response = self.get_expenses()

        self.assertEqual(
            response.context['total_expenses'], 5
        )

        self.assertEqual(
            response.context['total_amount'],
            Decimal('3300')
        )

    def test_search_title(self):

        response = self.get_expenses(search='LUNCH')

        self.assertEqual(
            response.context['total_expenses'], 1
        )

        self.assertEqual(
            response.context['total_amount'],
            Decimal('250')
        )

    def test_search_category(self):

        response = self.get_expenses(search='food')

        self.assertEqual(
            response.context['total_expenses'], 2
        )

    def test_category_filter(self):

        response = self.get_expenses(category='Food')

        self.assertEqual(
            response.context['total_expenses'], 2
        )

        self.assertEqual(
            response.context['total_amount'],
            Decimal('1450')
        )

    def test_date_range(self):

        response = self.get_expenses(
            start_date='2026-12-02',
            end_date='2026-12-04'
        )

        self.assertEqual(
            response.context['total_expenses'], 3
        )

        self.assertEqual(
            response.context['total_amount'],
            Decimal('2350')
        )

    def test_cross_month_date_range(self):

        response = self.get_expenses(
            start_date='2026-12-01',
            end_date='2027-01-01'
        )

        self.assertEqual(
            response.context['total_expenses'], 6
        )

        self.assertEqual(
            response.context['total_amount'],
            Decimal('3600')
        )

    def test_invalid_date_range(self):

        response = self.get_expenses(
            start_date='2026-12-10',
            end_date='2026-12-01'
        )

        self.assertFalse(
            response.context['filter_form'].is_valid()
        )

        self.assertContains(
            response,
            'Start date cannot be after end date.'
        )

    def test_invalid_date(self):

        response = self.get_expenses(
            start_date='2026-02-30'
        )

        self.assertFalse(
            response.context['filter_form'].is_valid()
        )

    def test_invalid_category(self):

        response = self.get_expenses(
            category='Invalid'
        )

        self.assertFalse(
            response.context['filter_form'].is_valid()
        )

    def test_combined_filters(self):

        response = self.get_expenses(
            search='Groceries',
            category='Food'
        )

        self.assertEqual(
            response.context['total_expenses'], 1
        )

        self.assertEqual(
            response.context['total_amount'],
            Decimal('1200')
        )

    def test_no_matching_expenses(self):

        response = self.get_expenses(
            search='Nonexistent Expense'
        )

        self.assertEqual(
            response.context['total_expenses'], 0
        )

        self.assertContains(
            response, 'No matching expenses found.'
        )

    def test_sorting(self):

        expected = {
            'newest': 'Internet',
            'oldest': 'Lunch',
            'highest': 'Groceries',
            'lowest': 'Lunch'
        }

        for sort, title in expected.items():

            with self.subTest(sort=sort):

                response = self.get_expenses(sort=sort)

                self.assertEqual(
                    response.context['expenses'][0].title,
                    title
                )

    def test_pagination(self):

        for number in range(7):

            Expense.objects.create(
                user=self.user,
                title=f'Extra Expense {number}',
                amount_paise=10000,
                category='Others',
                expense_date=date(2026, 12, 6)
            )

        response = self.get_expenses()

        self.assertEqual(
            len(response.context['expenses']), 10
        )

        self.assertEqual(
            response.context['total_expenses'], 12
        )

        self.assertEqual(
            response.context['total_amount'],
            Decimal('4000')
        )

        response = self.get_expenses(page=2)

        self.assertEqual(
            len(response.context['expenses']), 2
        )

    def test_user_isolation(self):

        response = self.get_expenses(
            search='Private Expense'
        )

        self.assertEqual(
            response.context['total_expenses'], 0
        )

    def test_csv_export(self):

        response = self.client.get(
            self.export_url,
            {'month': 12, 'year': 2026}
        )

        self.assertEqual(response.status_code, 200)

        self.assertIn(
            'text/csv',
            response['Content-Type']
        )

        self.assertIn(
            'expenses_2026_12.csv',
            response['Content-Disposition']
        )

        content = response.content.decode('utf-8-sig')

        rows = list(csv.reader(StringIO(content)))

        self.assertEqual(len(rows), 6)

        self.assertEqual(
            rows[0],
            [
                'Title',
                'Amount (INR)',
                'Category',
                'Date',
                'Description'
            ]
        )

        self.assertNotIn('Private Expense', content)

    def test_filtered_csv_export(self):

        response = self.client.get(
            self.export_url,
            {
                'month': 12,
                'year': 2026,
                'category': 'Food'
            }
        )

        content = response.content.decode('utf-8-sig')

        rows = list(csv.reader(StringIO(content)))

        self.assertEqual(len(rows), 3)

        self.assertTrue(
            all(row[2] == 'Food' for row in rows[1:])
        )

    def test_csv_formula_protection(self):

        Expense.objects.create(
            user=self.user,
            title='=1+1',
            amount_paise=10000,
            category='Others',
            expense_date=date(2026, 12, 6)
        )

        response = self.client.get(
            self.export_url,
            {
                'month': 12,
                'year': 2026,
                'category': 'Others'
            }
        )

        content = response.content.decode('utf-8-sig')

        rows = list(csv.reader(StringIO(content)))

        self.assertEqual(rows[1][0], "'=1+1")

    def test_invalid_csv_filters(self):

        response = self.client.get(
            self.export_url,
            {
                'start_date': '2026-12-10',
                'end_date': '2026-12-01'
            }
        )

        self.assertEqual(response.status_code, 400)

    def test_anonymous_export(self):

        self.client.logout()

        response = self.client.get(self.export_url)

        self.assertEqual(response.status_code, 302)

    def test_csv_exports_all_matching_records(self):

        for number in range(7):

            Expense.objects.create(
                user=self.user,
                title=f'Extra Expense {number}',
                amount_paise=10000,
                category='Others',
                expense_date=date(2026, 12, 6)
            )

        response = self.client.get(
            self.export_url,
            {
                'month': 12,
                'year': 2026,
                'page': 2
            }
        )

        content = response.content.decode('utf-8-sig')

        rows = list(csv.reader(StringIO(content)))

        self.assertEqual(len(rows), 13)
