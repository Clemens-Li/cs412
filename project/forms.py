''' Clemens Li | cl750@bu.edu | Forms (TransactionForm) '''
from django import forms
from .models import Transaction

class TransactionForm(forms.ModelForm):
    ''' A form for the creation of a new Transaction '''
    class Meta:
        ''' Form-level metadata (fields) '''
        model = Transaction
        fields = [
            "name",
            "is_payment", # put this up here so they can make the amount negative or positive before actually writing it
            "amount",
            "date_purchased",
            "transaction_category",
            
            "is_private"
        ]
        widgets = { # This makes the form for date_purchased whatever the browser's native date picker is
            "date_purchased": forms.DateInput( # For Windows, this looks like a calendar thing
                attrs={"type": "date"},
                format="%Y-%m-%d" # Year-Month-Date format
            )
        }