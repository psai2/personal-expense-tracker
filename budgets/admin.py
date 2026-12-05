from django.contrib import admin
from .models import MonthlyBudget


@admin.register(MonthlyBudget)
class MonthlyBudgetAdmin(admin.ModelAdmin):

    list_display = (
        'user',
        'month',
        'year',
        'amount'
    )

    list_filter = (
        'year',
        'month'
    )

    search_fields = (
        'user__username',
    )

    ordering = ('-year', '-month')

    list_per_page = 20