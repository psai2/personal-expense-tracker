
from decimal import Decimal
from django.db.models import Sum
from django.utils import timezone

from expenses.models import Expense
from .models import MonthlyBudget


def get_selected_month(request):
    today = timezone.localdate()

    try:
        month = int(request.GET.get('month', today.month))
        year = int(request.GET.get('year', today.year))

        if 1 <= month <= 12 and 2000 <= year <= 2100:
            return month, year

    except (ValueError, TypeError):
        pass

    return today.month, today.year


def get_budget_summary(user, month, year):

    budget = MonthlyBudget.objects.filter(
        user=user,
        month=month,
        year=year
    ).first()

    expenses = Expense.objects.filter(
        user=user,
        expense_date__month=month,
        expense_date__year=year
    )

    spent_paise = expenses.aggregate(
        total=Sum('amount_paise')
    )['total'] or 0

    spent = Decimal(spent_paise) / Decimal('100')

    summary = {
        'budget': budget,
        'spent': spent,
        'remaining': None,
        'utilization': None,
        'status': 'Not set',
        'exceeded': False
    }

    if budget is None:
        return summary

    remaining = budget.amount - spent

    utilization = (
        spent / budget.amount
    ) * Decimal('100')

    if utilization > 100:
        status = 'Over budget'
    elif utilization == 100:
        status = 'Budget fully used'
    elif utilization >= 90:
        status = 'Warning'
    elif utilization >= 70:
        status = 'Caution'
    else:
        status = 'Safe'

    summary.update({
        'remaining': remaining,
        'utilization': utilization,
        'status': status,
        'exceeded': remaining < 0
    })

    return summary
