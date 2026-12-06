
from decimal import Decimal
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.urls import reverse
from django.views.decorators.http import require_http_methods

from .services import get_spending_insights
from expenses.services import get_dashboard_summary

from .models import MonthlyBudget
from .forms import MonthlyBudgetForm
from .services import get_selected_month, get_budget_summary


@login_required
@require_http_methods(['GET', 'POST'])
def monthly_budget(request):

    month, year = get_selected_month(request)

    if request.method == 'POST':
        form = MonthlyBudgetForm(request.POST)

        if form.is_valid():

            month = form.cleaned_data['month']
            year = form.cleaned_data['year']
            amount = form.cleaned_data['amount']

            amount_paise = int(
                amount * Decimal('100')
            )

            with transaction.atomic():
                MonthlyBudget.objects.update_or_create(
                    user=request.user,
                    month=month,
                    year=year,
                    defaults={
                        'amount_paise': amount_paise
                    }
                )

            url = reverse('monthly_budget')

            return redirect(
                f'{url}?month={month}&year={year}'
            )

    else:
        budget = MonthlyBudget.objects.filter(
            user=request.user,
            month=month,
            year=year
        ).first()

        initial = {
            'month': month,
            'year': year
        }

        if budget:
            initial['amount'] = budget.amount

        form = MonthlyBudgetForm(initial=initial)

    summary = get_budget_summary(
        request.user,
        month,
        year
    )

    context = {
        'form': form,
        'month': month,
        'year': year,
        'summary': summary
    }

    return render(
        request,
        'budgets/budget.html',
        context
    )


@login_required
def spending_insights(request):

    month, year = get_selected_month(request)

    summary = get_dashboard_summary(
        request.user, month, year
    )

    insights = get_spending_insights(
        request.user, month, year
    )

    context = {
        'month': month,
        'year': year,
        'summary': summary,
        'insights': insights
    }

    return render(
        request,
        'budgets/insights.html',
        context
    )
