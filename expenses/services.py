from .models import Expense
from decimal import Decimal
from django.db.models import Sum, Count
from .models import Expense, ExpenseCategory
from budgets.services import get_budget_summary
from django.db.models import Q
from budgets.services import get_selected_month
from .forms import ExpenseFilterForm


def find_duplicate_expense(expense):
    matching_expenses = Expense.objects.filter(
        user=expense.user,
        amount_paise=expense.amount_paise,
        expense_date=expense.expense_date
    )

    if expense.pk:
        matching_expenses = matching_expenses.exclude(
            pk=expense.pk
        )

    normalized_title = expense.title.strip().casefold()

    for existing_expense in matching_expenses:
        existing_title = existing_expense.title.strip().casefold()

        if existing_title == normalized_title:
            return existing_expense

    return None


def get_dashboard_summary(user, month, year):

    expenses = Expense.objects.filter(
        user=user,
        expense_date__month=month,
        expense_date__year=year
    )

    budget_summary = get_budget_summary(
        user, month, year
    )

    total_spent = budget_summary['spent']

    category_data = expenses.values('category').annotate(
        total_paise=Sum('amount_paise'),
        expense_count=Count('id')
    )

    category_lookup = {
        item['category']: item
        for item in category_data
    }

    category_totals = []

    for value, label in ExpenseCategory.choices:

        data = category_lookup.get(value, {})

        amount = Decimal(
            data.get('total_paise', 0)
        ) / Decimal('100')

        count = data.get('expense_count', 0)

        percentage = Decimal('0')

        if total_spent > 0:
            percentage = (
                amount / total_spent
            ) * Decimal('100')

        category_totals.append({
            'category': label,
            'amount': amount,
            'count': count,
            'percentage': percentage
        })

    category_totals.sort(
        key=lambda item: item['amount'],
        reverse=True
    )

    highest_amount = max(
        (item['amount'] for item in category_totals),
        default=Decimal('0')
    )

    highest_categories = [
        item['category']
        for item in category_totals
        if item['amount'] == highest_amount
        and highest_amount > 0
    ]

    return {
        'budget_summary': budget_summary,
        'total_expenses': expenses.count(),
        'total_spent': total_spent,
        'category_totals': category_totals,
        'highest_categories': highest_categories,
        'recent_expenses': expenses[:5]
    }


def get_filtered_expenses(request):

    month, year = get_selected_month(request)

    form = ExpenseFilterForm(request.GET)

    expenses = Expense.objects.filter(
        user=request.user
    )

    if not form.is_valid():

        return expenses.none(), form, month, year

    search = form.cleaned_data.get('search')
    category = form.cleaned_data.get('category')
    start_date = form.cleaned_data.get('start_date')
    end_date = form.cleaned_data.get('end_date')
    sort = form.cleaned_data.get('sort')

    if start_date or end_date:

        if start_date:
            expenses = expenses.filter(
                expense_date__gte=start_date
            )

        if end_date:
            expenses = expenses.filter(
                expense_date__lte=end_date
            )

    else:

        expenses = expenses.filter(
            expense_date__month=month,
            expense_date__year=year
        )

    if search:

        expenses = expenses.filter(
            Q(title__icontains=search) |
            Q(category__icontains=search)
        )

    if category:

        expenses = expenses.filter(
            category=category
        )

    if sort == 'oldest':

        expenses = expenses.order_by(
            'expense_date', 'id'
        )

    elif sort == 'highest':

        expenses = expenses.order_by(
            '-amount_paise', '-expense_date', '-id'
        )

    elif sort == 'lowest':

        expenses = expenses.order_by(
            'amount_paise', '-expense_date', '-id'
        )

    else:

        expenses = expenses.order_by(
            '-expense_date', '-id'
        )

    return expenses, form, month, year
