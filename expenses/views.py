
from decimal import Decimal
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .services import find_duplicate_expense
from .models import Expense
from .forms import ExpenseForm
from budgets.services import get_selected_month
from .services import get_dashboard_summary

from budgets.services import get_spending_insights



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
def expense_list(request):
    expenses = Expense.objects.filter(user=request.user)

    total_expenses = expenses.count()

    total_amount = sum(
        (expense.amount for expense in expenses),
        Decimal('0.00')
    )

    context = {
        'expenses': expenses,
        'total_expenses': total_expenses,
        'total_amount': total_amount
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

            return redirect('expense_list')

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

            return redirect('expense_list')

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
        expense.delete()

        return redirect('expense_list')

    context = {
        'expense': expense
    }

    return render(
        request,
        'expenses/confirm_delete.html',
        context
    )
