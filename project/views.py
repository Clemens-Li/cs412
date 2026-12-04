''' Clemens Li | cl750@bu.edu | Views (GroupListView, GroupDetailView, TransactionListView, TransactionDetailView, CreateTransactionView, Authentication Views)'''
from django.shortcuts import render
from django.views.generic import CreateView, DetailView, ListView, TemplateView
from django.contrib.auth import login
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.views import LoginView
from django.urls import reverse, reverse_lazy
from .forms import *
from .models import *

# Create your views here.
class ProjectLoginRequiredMixin(LoginRequiredMixin):
    ''' Custom LoginRequiredMixin so that get_login_url can be inherited '''
    def get_login_url(self):
        ''' Where to redirect an unauthenticated user '''
        return reverse("login") # for redirection

class GroupListView(ProjectLoginRequiredMixin, ListView):
    ''' A view template to display all Group instances '''
    model = Group
    template_name = "project/group_list.html"
    context_object_name = "groups"

    def get_queryset(self):
        ''' Returns a query set of all Group instances accessible by current User '''
        return Group.objects.filter(membership__user=self.request.user).distinct() # default reverse query

class GroupDetailView(ProjectLoginRequiredMixin, DetailView):
    ''' A view template to display a single Group instance '''
    model = Group
    template_name = "project/group_detail.html"
    context_object_name = "group"

    def get_queryset(self):
        ''' Returns a query set of all Group instances accessible by current User '''
        return Group.objects.filter(membership__user=self.request.user).distinct() # default reverse query

    def get_context_data(self, **kwargs):
        ''' Returns contextual data for a single Group instance '''
        context = super().get_context_data(**kwargs)
        context["memberships"] = Membership.objects.filter(group=self.object) # all Memberships for the view's Group instance
        context["transactions"] = Transaction.objects.filter(user__memberships__group=self.object, # all Transactions made by members
                                                             is_private=False, # all non-private Transaction instances
                                                             is_payment=(self.object.budget_type == "Spending Limit")) # Removes deposits for spending limits, and payments for saving goals
        return context

class TransactionListView(ProjectLoginRequiredMixin, ListView):
    ''' A view template to display all of the Transaction instances for a User '''
    model = Transaction
    template_name = "project/transaction_list.html"
    context_object_name = "transactions"

    def get_queryset(self):
        ''' Returns a query set of all Transaction instances accessible by current User '''
        return Transaction.objects.filter(user=self.request.user).order_by("-date_purchased") # minus sign orders query results

class TransactionDetailView(ProjectLoginRequiredMixin, DetailView):
    ''' A view template to display a single Transaction instance '''
    model = Transaction
    template_name = "project/transaction_detail.html"
    context_object_name = "transaction"

    def get_queryset(self):
        ''' Returns a query set of all Transaction instances accessible by current User '''
        return Transaction.objects.filter(user=self.request.user).order_by("-date_purchased") # minus sign orders query results

# Authentication Views
class ProjectLoginView(LoginView):
    ''' A view template that displays the log in page for a User '''
    template_name = "project/login.html"
    redirect_authenticated_user = True # if User is already logged in, redirect

    def get_default_redirect_url(self):
        ''' Returns a redirect URL for authenticated users '''
        return reverse("group_list")
    
class SignUpView(CreateView):
    ''' A view template that displays the sign up form for a Profile/User '''
    form_class = UserCreationForm
    template_name = "project/signup.html"
    success_url = reverse_lazy("group_list") # avoid loading conflict

    def form_valid(self, form):
        ''' Defines the response behavior for a valid form submission '''
        response = super().form_valid(form) # sets self.object to saved user
        Profile.objects.create(user=self.object)
        login(self.request, self.object) # login after successful profile creation
        return response

class CreateTransactionView(CreateView):
    ''' A view template that displays the form for a Transaction creation '''
    form_class = TransactionForm
    template_name = "project/create_transaction_form.html"
    success_url = reverse_lazy("transaction_list") # still a little unclear on lazy vs. regular, let me research

    def form_valid(self, form):
        ''' Defines the response behavior for a valid form submission '''
        amount = form.cleaned_data["amount"]
        form.instance.user = self.request.user
        form.instance.amount = -amount if form.cleaned_data["is_payment"] else amount
        return super().form_valid(form)