''' Clemens Li | cl750@bu.edu | Models (Profile, BudgetType, Group, Membership, Transaction) '''
from django.contrib.auth.models import User
from django.db import models

# Create your models here.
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
    join_date = models.DateTimeField(auto_now_add=True) # Avoid update per save
    budget_type = models.CharField(
        max_length=30,
        choices=[ # format is (value, label)
            ("Spending limit", "Spending limit"), # For ceiling bound
            ("Savings goal", "Savings goal") # For floor bound
        ]
    ) # Changed Budget Type from a model to a field for simplicity
    budget_goal = models.DecimalField(max_digits=11, decimal_places=2)
    streak = models.PositiveIntegerField(default=0)
    progress = models.DecimalField(max_digits=11, decimal_places=2)

    def __str__(self):
        ''' Text representation of a Group '''
        return f"{self.name} | Goal: {self.budget_goal} | Progress: {self.progress}"

class Membership(models.Model):
    ''' The data for a Membership instance (relation between Profile and Group) '''
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="memberships") # so I can reverse access as user.memberships.all() or user__memberships__group or somethign
    group = models.ForeignKey(Group, on_delete=models.CASCADE)
    join_date = models.DateTimeField(auto_now_add=True) # on creation so not whenever a membership is saved
    contribution = models.DecimalField(max_digits=11, decimal_places=2)

    class Meta:
        ''' Model-level metadata for Membership '''
        constraints = [
            models.UniqueConstraint(fields=["user", "group"], name="unique_user") # avoiding dupe memberships
        ]

    def __str__(self):
        ''' Text representation of a Membership '''
        return f"{self.user.get_username()} in {self.group.name}"

class Transaction(models.Model):
    ''' The data for a Transaction instance '''
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    amount = models.DecimalField(max_digits=11, decimal_places=2) # Should be good unless your transaction is like a company or something, which in that case why are you using this
    date_purchased = models.DateField() # user adds this date, so not auto
    transaction_category = models.CharField(max_length=100, blank=False)
    is_purchase = models.BooleanField(default=True)
    is_private = models.BooleanField(default=False)

    def __str__(self):
        ''' Text representation of a Transaction '''
        return f"{self.user} | {"Purchase" if self.is_purchase else "Deposit "} of ${self.amount}"