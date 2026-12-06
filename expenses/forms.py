import unicodedata
from decimal import Decimal
from django import forms
from .models import Expense


class ExpenseForm(forms.ModelForm):

    amount = forms.DecimalField(
        max_digits=10,
        decimal_places=2,
        min_value=Decimal('0.01'),
        label='Amount (₹)'
    )

    class Meta:
        model = Expense

        fields = [
            'title',
            'amount',
            'category',
            'expense_date',
            'description'
        ]

        labels = {
            'title': 'Expense title',
            'expense_date': 'Expense date',
            'description': 'Description (optional)'
        }

        widgets = {
            'title': forms.TextInput(
                attrs={
                    'placeholder': 'e.g. College lunch',
                    'class': 'form-control'
                }
            ),

            'category': forms.Select(
                attrs={'class': 'form-control'}
            ),

            'expense_date': forms.DateInput(
                format='%Y-%m-%d',
                attrs={
                    'type': 'date',
                    'class': 'form-control'
                }
            ),

            'description': forms.Textarea(
                attrs={
                    'rows': 3,
                    'placeholder': 'Add a note about your expense',
                    'class': 'form-control'
                }
            )
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields['amount'].widget.attrs.update({
            'placeholder': '0.00',
            'class': 'form-control'
        })

        if self.instance.pk:
            self.fields['amount'].initial = self.instance.amount

    def clean_title(self):
        title = self.cleaned_data['title'].strip()

        has_visible_character = any(
            not character.isspace()
            and unicodedata.category(character) not in ('Cf', 'Cc')
            for character in title
        )

        if not has_visible_character:
            raise forms.ValidationError(
                'Please enter a valid expense title.'
            )

        return title

    def save(self, commit=True):
        expense = super().save(commit=False)

        amount = self.cleaned_data['amount']

        expense.amount_paise = int(
            (amount * 100).to_integral_value()
        )

        if commit:
            expense.save()

        return expense
