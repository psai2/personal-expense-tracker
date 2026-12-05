from django.contrib import admin
from .models import Expense


@admin.register(Expense)
class ExpenseAdmin(admin.ModelAdmin):

    list_display = (
        'title',
        'user',
        'amount',
        'category',
        'expense_date'
    )

    list_filter = (
        'category',
        'expense_date'
    )

    search_fields = (
        'title',
        'user__username'
    )

    ordering = ('-expense_date', '-id')

    readonly_fields = (
        'created_at',
        'updated_at'
    )

    list_per_page = 20