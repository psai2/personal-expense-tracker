
from decimal import Decimal
from django.db.models import Sum
from django.utils import timezone

from expenses.models import Expense
from .models import MonthlyBudget

from calendar import monthrange
from decimal import ROUND_DOWN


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


def get_spending_insights(user, month, year, today=None):

    if today is None:
        today = timezone.localdate()

    summary = get_budget_summary(user, month, year)

    total_days = monthrange(year, month)[1]

    is_current_month = (
        month == today.month and year == today.year
    )

    insights = {
        'is_current_month': is_current_month,
        'total_days': total_days,
        'elapsed_days': None,
        'remaining_days': None,
        'month_completed': None,
        'daily_allowance': None,
        'projected_spending': None,
        'projected_excess': None,
        'pace_difference': None,
        'pace_status': None,
        'budget_used': None
    }

    if not is_current_month:
        return insights

    elapsed_days = today.day
    remaining_days = total_days - elapsed_days

    month_completed = (
        Decimal(elapsed_days) / Decimal(total_days)
    ) * Decimal('100')

    spent_paise = Expense.objects.filter(
        user=user,
        expense_date__month=month,
        expense_date__year=year,
        expense_date__lte=today
    ).aggregate(
        total=Sum('amount_paise')
    )['total'] or 0

    spent = Decimal(spent_paise) / Decimal('100')

    projected_spending = (
        spent / Decimal(elapsed_days)
    ) * Decimal(total_days)

    insights.update({
        'elapsed_days': elapsed_days,
        'remaining_days': remaining_days,
        'month_completed': month_completed,
        'projected_spending': projected_spending
    })

    budget = summary['budget']

    if budget is None:
        return insights

    remaining = summary['remaining']

    daily_allowance = Decimal('0')

    if remaining > 0 and remaining_days > 0:

        daily_allowance = (
            remaining / Decimal(remaining_days)
        ).quantize(
            Decimal('0.01'),
            rounding=ROUND_DOWN
        )

    projected_excess = max(
        projected_spending - budget.amount,
        Decimal('0')
    )

    budget_used = (
        spent / budget.amount
    ) * Decimal('100')

    pace_difference = budget_used - month_completed

    if pace_difference > 0:
        pace_status = 'Faster than planned'

    elif pace_difference < 0:
        pace_status = 'Slower than planned'

    else:
        pace_status = 'On track'

    insights.update({
        'daily_allowance': daily_allowance,
        'projected_excess': projected_excess,
        'pace_difference': pace_difference,
        'pace_status': pace_status,
        'budget_used': budget_used
    })

    return insights
