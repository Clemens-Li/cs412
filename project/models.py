''' Clemens Li | cl750@bu.edu | Models (Profile, Group, Membership, Transaction) '''
from django.contrib.auth.models import User
from django.db import models
from decimal import Decimal # for calculation
import uuid # Group inviting
# Create your models here.

def transaction_sum(transactions):
    ''' A helper function for quick bulk transaction calculations '''
    return transactions.aggregate(total=models.Sum("amount"))["total"] or Decimal("0.00") # return either the sum or 0.00

class Profile(models.Model):
    ''' The data for a Profile instance '''
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="project_profile") # One to ONe Field is better than FK imo; had to name it project_profile bc of the insta conflict
    display_name = models.CharField(max_length=100, blank=True)
    join_date = models.DateTimeField(auto_now_add=True) # Avoid update per save
    profile_picture = models.ImageField(blank=True)

    def __str__(self):
        ''' Text representation of a Profile '''
        return f"{self.display_name} | Joined: {self.join_date}"

class Group(models.Model):
    ''' The data for a Group instance '''
    name = models.CharField(max_length=100, blank=False)
    owner = models.ForeignKey(User, related_name="owned_groups", on_delete=models.CASCADE)
    join_date = models.DateTimeField(auto_now_add=True) # Avoid update per save
    budget_type = models.CharField(
        max_length=30,
        choices=[ # format is (value, label)
            ("Spending Limit", "Spending Limit"), # For floor threshold, takes only payments
            ("Savings Goal", "Savings Goal") # For ceiling threshold, takes only deposits
        ]
    ) # Changed Budget Type from a model to a field for simplicity
    budget_goal = models.DecimalField(max_digits=11, decimal_places=2)
    streak = models.PositiveIntegerField(default=0)
    progress = models.DecimalField(max_digits=11, decimal_places=2, default=Decimal("0.00")) # can turn into percentage in views
    invite_code = models.UUIDField(default=uuid.uuid4, unique=True, editable=False) # Creates a permanent unique ID code for each Group.

    def progress_sum(self): # will use this to update progress field constantly in view
        ''' Calculates the sum of all transactions counting towards the current Group '''
        transactions = Transaction.objects.filter(user__memberships__group=self) # all transactions made by Users in the Group
        payments = transaction_sum(transactions.filter(is_payment=True))
        deposits = transaction_sum(transactions.filter(is_payment=False))
        if self.budget_type == "Savings Goal":
            return deposits
        else:
            return payments

    def __str__(self):
        ''' Text representation of a Group '''
        goal = f"{self.budget_goal}" if self.budget_type == "Savings Goal" else f"-{self.budget_goal}"
        return f"{self.name} | {self.budget_type}: {goal} | Progress: {self.progress_sum()}"

class Membership(models.Model):
    ''' The data for a Membership instance (relation between Profile and Group) '''
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="memberships") # so I can reverse access as user.memberships.all() or user__memberships__group or somethign
    group = models.ForeignKey(Group, on_delete=models.CASCADE)
    join_date = models.DateTimeField(auto_now_add=True) # on creation so not whenever a membership is saved
    contribution = models.DecimalField(max_digits=11, decimal_places=2, default=Decimal("0.00")) # Should be good unless you're like a trillionaire or something, which in that case why are you using this

    def contribution_sum(self): # will use this to update contribution field constantly through view
        ''' A helper function to calculate the total net contribution of a User to a Group '''
        transactions = Transaction.objects.filter(user=self.user)
        payments = transaction_sum(transactions.filter(is_payment=True)) # sum of all payments by User
        deposits = transaction_sum(transactions.filter(is_payment=False)) # sum of all deposits by User
        if self.group.budget_type == "Savings Goal":
            return deposits
        else:
            return payments


    class Meta:
        ''' Model-level metadata for Membership '''
        constraints = [
            models.UniqueConstraint(fields=["user", "group"], name="unique_user") # avoiding dupe memberships
        ]

    def __str__(self):
        ''' Text representation of a Membership '''
        return f"{self.user.get_username()} in {self.group.name} ({self.group.budget_type}) | Contribution: {self.contribution_sum()}"

class Transaction(models.Model):
    ''' The data for a Transaction instance '''
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    name = models.CharField(max_length=100, blank=False, default="") # migrations problem, so I had to add a default
    amount = models.DecimalField(max_digits=11, decimal_places=2) # Can be any sign, I'll normalize with save() so it's still right
    date_purchased = models.DateField() # user adds this date, so not auto
    transaction_category = models.CharField(
        max_length=30,
        choices=[
            ("Food", "Food"),
            ("Clothes", "Clothes"),
            ("Service", "Service"),
            ("Home", "Home"),
            ("Other", "Other"),
            ("Deposit", "Deposit")
        ])
    is_payment = models.BooleanField(default=True) # Either a payment or a deposit; keep amount absolute positive right now and then i'll make it negative based off this boolean in view
    is_private = models.BooleanField(default=False)

    def save(self, *args, **kwargs):
        ''' Defines behavior upon the saving of a Transaction instance '''
        self.amount = abs(self.amount) # normalize all payments to absolute value
        if self.is_payment:
            self.amount = -self.amount # Then change payments to negative
        super().save(*args, **kwargs)

    def __str__(self):
        ''' Text representation of a Transaction '''
        placeholder = "Purchase" if self.is_payment else "Deposit"
        return f"{self.user} | {self.transaction_category} | {placeholder} of ${self.amount}"