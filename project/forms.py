''' Clemens Li | cl750@bu.edu | Forms (TransactionForm, GroupForm, SignUpForm, ProfileForm) '''
from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import Transaction, Group, Profile

class TransactionForm(forms.ModelForm):
    ''' A form for CRUD operations on Transaction instances '''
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

class GroupForm(forms.ModelForm):
    ''' A form for CRUD operations on Group instances '''
    class Meta:
        ''' Form-level metadata (fields) '''
        model = Group
        fields = ["name", "budget_type", "budget_goal"]

class SignUpForm(UserCreationForm):
    ''' A form for the creation of a new User (as well as field submission for the linked Profile)'''
    display_name = forms.CharField(max_length=100)
    profile_picture = forms.ImageField(required=False) # I don't put these in Meta because these are from Profile not User

class ProfilePictureInput(forms.ClearableFileInput):
    ''' An input form just for the ProfileForm image submission '''
    template_name = "project/widgets/profile_picture_input.html"

class ProfileForm(forms.ModelForm):
    ''' A form for CRUD operations on Profile instances '''
    class Meta:
        ''' Form-level metadata (fields) '''
        model = Profile
        fields = ["display_name", "profile_picture"]
        widgets = {
            "profile_picture": ProfilePictureInput(), # just to input the profile image directly
        }