from decimal import Decimal
from django.db import models
from django.conf import settings


class ExpenseCategory(models.TextChoices):

    FOOD = 'Food', 'Food'
    TRAVEL = 'Travel', 'Travel'
    SHOPPING = 'Shopping', 'Shopping'
    BILLS = 'Bills', 'Bills'
    ENTERTAINMENT = 'Entertainment', 'Entertainment'
    OTHERS = 'Others', 'Others'


class Expense(models.Model):

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE
    )

    title = models.CharField(max_length=100)

    amount_paise = models.PositiveBigIntegerField()

    category = models.CharField(
        max_length=20,
        choices=ExpenseCategory.choices
    )

    expense_date = models.DateField()

    description = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-expense_date', '-id']

        constraints = [
            models.CheckConstraint(
                condition=models.Q(amount_paise__gt=0),
                name='expense_amount_positive'
            ),
            models.CheckConstraint(
                condition=models.Q(
                    category__in=ExpenseCategory.values
                ),
                name='expense_category_valid'
            )
        ]

    def __str__(self):
        return self.title

    @property
    def amount(self):
        return (
            Decimal(self.amount_paise) / Decimal('100')
        ).quantize(Decimal('0.01'))