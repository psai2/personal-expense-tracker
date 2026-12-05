from decimal import Decimal

from django.db import models
from django.conf import settings


class MonthlyBudget(models.Model):

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE
    )

    month = models.PositiveSmallIntegerField()

    year = models.PositiveSmallIntegerField()

    amount_paise = models.PositiveBigIntegerField()

    class Meta:
        ordering = ['-year', '-month']

        constraints = [
            models.CheckConstraint(
                condition=models.Q(amount_paise__gt=0),
                name='budget_amount_positive'
            ),

            models.CheckConstraint(
                condition=models.Q(month__gte=1, month__lte=12),
                name='budget_month_valid'
            ),

            models.CheckConstraint(
                condition=models.Q(year__gte=2000, year__lte=2100),
                name='budget_year_valid'
            ),

            models.UniqueConstraint(
                fields=['user', 'month', 'year'],
                name='unique_user_monthly_budget'
            )
        ]

    def __str__(self):
        return f'{self.user.username} - {self.month:02d}/{self.year}'

    @property
    def amount(self):
        return (
            Decimal(self.amount_paise) / Decimal('100')
        ).quantize(Decimal('0.01'))