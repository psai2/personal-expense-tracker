
from .models import Expense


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
