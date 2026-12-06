from decimal import Decimal
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .services import find_duplicate_expense
from .models import Expense
from .forms import ExpenseForm
from budgets.services import get_selected_month
from .services import get_dashboard_summary
from budgets.services import get_spending_insights
import csv
from django.core.paginator import Paginator
from django.db.models import Sum
from django.http import HttpResponse
from django.urls import reverse
from django.views.decorators.http import require_GET

from .services import get_filtered_expenses


@login_required
def dashboard(request):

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
        'dashboard.html',
        context
    )



@login_required
@require_GET
def expense_list(request):

    expenses, form, month, year = get_filtered_expenses(
        request
    )

    total_expenses = expenses.count()

    total_paise = expenses.aggregate(
        total=Sum('amount_paise')
    )['total'] or 0

    total_amount = Decimal(total_paise) / Decimal('100')

    paginator = Paginator(expenses, 10)

    page_obj = paginator.get_page(
        request.GET.get('page')
    )

    query_params = request.GET.copy()

    query_params.pop('page', None)

    query_params['month'] = month
    query_params['year'] = year

    context = {
        'expenses': page_obj.object_list,
        'page_obj': page_obj,
        'total_expenses': total_expenses,
        'total_amount': total_amount,
        'filter_form': form,
        'month': month,
        'year': year,
        'query_string': query_params.urlencode()
    }

    return render(
        request,
        'expenses/expense_list.html',
        context
    )



@login_required
def add_expense(request):
    if request.method == 'POST':
        form = ExpenseForm(request.POST)

        if form.is_valid():
            expense = form.save(commit=False)
            expense.user = request.user

            duplicate = find_duplicate_expense(expense)

            confirm_duplicate = (
                request.POST.get('confirm_duplicate') == 'yes'
            )

            if duplicate and not confirm_duplicate:
                context = {
                    'form': form,
                    'expense': expense,
                    'duplicate': duplicate
                }

                return render(
                    request,
                    'expenses/confirm_duplicate.html',
                    context
                )

            expense.save()
            return redirect_to_expense_month(expense.expense_date)

    else:
        form = ExpenseForm()

    context = {
        'form': form,
        'page_title': 'Add Expense'
    }

    return render(
        request,
        'expenses/expense_form.html',
        context
    )




@login_required
def edit_expense(request, pk):
    expense = get_object_or_404(
        Expense,
        pk=pk,
        user=request.user
    )

    if request.method == 'POST':
        form = ExpenseForm(
            request.POST,
            instance=expense
        )

        if form.is_valid():
            expense = form.save(commit=False)

            duplicate = find_duplicate_expense(expense)

            confirm_duplicate = (
                request.POST.get('confirm_duplicate') == 'yes'
            )

            if duplicate and not confirm_duplicate:
                context = {
                    'form': form,
                    'expense': expense,
                    'duplicate': duplicate
                }

                return render(
                    request,
                    'expenses/confirm_duplicate.html',
                    context
                )

            expense.save()
            return redirect_to_expense_month(expense.expense_date)

    else:
        form = ExpenseForm(instance=expense)

    context = {
        'form': form,
        'page_title': 'Edit Expense'
    }

    return render(
        request,
        'expenses/expense_form.html',
        context
    )




@login_required
def delete_expense(request, pk):

    expense = get_object_or_404(
        Expense,
        pk=pk,
        user=request.user
    )

    if request.method == 'POST':

        expense_date = expense.expense_date

        expense.delete()

        return redirect_to_expense_month(expense_date)

    context = {
        'expense': expense
    }

    return render(
        request,
        'expenses/confirm_delete.html',
        context
    )



def safe_csv_value(value):

    value = str(value)

    if value.lstrip().startswith(
        ('=', '+', '-', '@')
    ) or value.startswith(('\t', '\r', '\n')):

        return "'" + value

    return value


@login_required
@require_GET
def export_expenses(request):

    expenses, form, month, year = get_filtered_expenses(
        request
    )

    if not form.is_valid():

        return HttpResponse(
            'Invalid expense filters.',
            status=400
        )

    response = HttpResponse(
        content_type='text/csv; charset=utf-8'
    )

    response['Content-Disposition'] = (
        f'attachment; filename="expenses_{year}_{month:02d}.csv"'
    )

    response.write('\ufeff')

    writer = csv.writer(response)

    writer.writerow([
        'Title',
        'Amount (INR)',
        'Category',
        'Date',
        'Description'
    ])

    for expense in expenses.iterator():

        writer.writerow([
            safe_csv_value(expense.title),
            f'{expense.amount:.2f}',
            expense.category,
            expense.expense_date.isoformat(),
            safe_csv_value(expense.description)
        ])

    return response


def redirect_to_expense_month(expense_date):

    url = reverse('expense_list')

    month = expense_date.month
    year = expense_date.year

    return redirect(
        f'{url}?month={month}&year={year}'
    )
