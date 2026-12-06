
from decimal import Decimal
from django import forms


class MonthlyBudgetForm(forms.Form):

    month = forms.TypedChoiceField(
        choices=[
            (1, 'January'),
            (2, 'February'),
            (3, 'March'),
            (4, 'April'),
            (5, 'May'),
            (6, 'June'),
            (7, 'July'),
            (8, 'August'),
            (9, 'September'),
            (10, 'October'),
            (11, 'November'),
            (12, 'December')
        ],
        coerce=int
    )

    year = forms.IntegerField(
        min_value=2000,
        max_value=2100
    )

    amount = forms.DecimalField(
        max_digits=10,
        decimal_places=2,
        min_value=Decimal('0.01'),
        label='Monthly budget (₹)'
    )
