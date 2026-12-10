''' Clemens Li | cl750@bu.edu | Views '''
from django.shortcuts import redirect
from django.views.generic import CreateView, DetailView, ListView, DeleteView, TemplateView, UpdateView, View
from django.contrib.auth import login, logout
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.views import LoginView
from django.urls import reverse, reverse_lazy
from django.http import HttpResponseForbidden # So I don't just have mystery crashes for stuff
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
                                                             is_payment=(self.object.budget_type == "Spending Limit")) # Removes deposits for spending limits, and payments for saving goals
        context["invite_url"] = self.request.build_absolute_uri(reverse("group_invite", kwargs={"invite_code": self.object.invite_code})) # Builds the proper URL using the invite code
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
    form_class = SignUpForm # has custom fields for display_name and profile_picture besides just the User signup
    template_name = "project/signup.html"
    success_url = reverse_lazy("group_list") # avoid loading conflict

    def form_valid(self, form):
        ''' Defines the response behavior for a valid form submission '''
        response = super().form_valid(form) # sets self.object to saved user
        Profile.objects.create(user=self.object, display_name=form.cleaned_data["display_name"], profile_picture=form.cleaned_data["profile_picture"])
        login(self.request, self.object) # login after successful profile creation
        return response

class CreateTransactionView(ProjectLoginRequiredMixin, CreateView):
    ''' A view template that displays the form for a Transaction creation '''
    form_class = TransactionForm # Transaction model
    template_name = "project/create_transaction_form.html"
    success_url = reverse_lazy("transaction_list") # still a little unclear on lazy vs. regular, let me research

    def form_valid(self, form):
        ''' Defines the response behavior for a valid form submission '''
        amount = form.cleaned_data["amount"]
        form.instance.user = self.request.user
        form.instance.amount = -amount if form.cleaned_data["is_payment"] else amount
        return super().form_valid(form)

class CreateGroupView(ProjectLoginRequiredMixin, CreateView):
    ''' A view template that displays the form for a Group creation '''
    form_class = GroupForm # Group model
    template_name = "project/create_group_form.html"

    def form_valid(self, form):
        ''' Defines the response behavior for a valid form submission '''
        group = form.save(commit=False)
        group.owner = self.request.user
        group.save()
        Membership.objects.create(user=self.request.user, group=group) # Adds the current user to the new group
        return redirect("group", pk=group.pk) # after group creation, go back to group detail

class InviteGroupView(ProjectLoginRequiredMixin, View):
    ''' A view that allows an authenticated User to join a Group via invite code '''
    def get(self, request, invite_code):
        ''' Handles the incoming GET request to create a new Membership relation and redirect to the group site '''
        group = Group.objects.get(invite_code=invite_code)
        Membership.objects.get_or_create(user=request.user, group=group) # Create a Group Membership for the User if it doesn't have one already
        return redirect("group", pk=group.pk)

class LeaveGroupView(ProjectLoginRequiredMixin, View):
    ''' A view that allows an authenticated User to leave a Group '''
    def post(self, request, pk):
        ''' Handles the incoming POST request to delete the Membership relation '''
        membership = Membership.objects.get(user=request.user, group__pk=pk)
        group = membership.group
        if membership.group.owner_id == request.user.id:
            return HttpResponseForbidden("Owners must delete the group instead.") # This is only if the owner uses direct link, I made sure they only have a delete group button on the UI
        membership.delete()
        # no longer useful because I added owner
        # if not Membership.objects.filter(group=group).exists(): # if there aren't any users left
        #     group.delete() # delete (I should really make an owner attribute)
        return redirect("group_list")

class ProfileDetailView(ProjectLoginRequiredMixin, DetailView):
    ''' A view template that displays the current User's profile '''
    model = Profile
    template_name = "project/profile_detail.html"
    context_object_name = "profile"

    def get_object(self, queryset=None):
        ''' Overrides default behavior to get the profile of the current User '''
        return self.request.user.project_profile

class DeleteProfileView(ProjectLoginRequiredMixin, DeleteView):
    ''' A view that allows a User to delete its Profile + itself '''
    model = User
    template_name = "project/delete_profile_confirm.html"
    success_url = reverse_lazy("login") # go back to login page after I delete

    def get_object(self, queryset=None):
        ''' Returns the User itself for deletion '''
        return self.request.user

    def form_valid(self, form):
        ''' Defines the response behavior for a valid form submission (logout after deletion)'''
        response = super().form_valid(form)
        logout(self.request) # ends user session
        return response

class UpdateGroupView(ProjectLoginRequiredMixin, UpdateView):
    ''' A view that allows an authenticated User to update a Group '''
    form_class = GroupForm # borrows the same GroupForm as CreateGroupView, Group model
    template_name = "project/update_group_form.html"
    success_url = reverse_lazy("group_list")

    def get_queryset(self):
        ''' Returns a query set of all Groups the User is allowed to update '''
        return Group.objects.filter(owner=self.request.user)

class UpdateProfileView(ProjectLoginRequiredMixin, UpdateView):
    ''' A view that allows an authenticated User to update its own Profile '''
    form_class = ProfileForm # Profile model
    template_name = "project/update_profile_form.html"
    success_url = reverse_lazy("profile")

    def get_object(self, queryset=None):
        ''' Overrides default behavior to get the profile of the current User '''
        return self.request.user.project_profile

class UpdateTransactionView(ProjectLoginRequiredMixin, UpdateView):
    ''' A view that allows an authenticated User to update a Transaction '''
    form_class = TransactionForm # Transaction model
    template_name = "project/update_transaction_form.html"
    success_url = reverse_lazy("transaction_list") # Return to the transaction list

    def get_queryset(self):
        ''' Returns a query set of all Transactions the User can update '''
        return Transaction.objects.filter(user=self.request.user)

class DeleteGroupView(ProjectLoginRequiredMixin, DeleteView):
    ''' A view that allows a User to delete a Group that it owns '''
    model = Group
    template_name = "project/delete_group_confirm.html" # confirmation page
    success_url = reverse_lazy("group_list") # go back to group lists after deleting group

    def get_queryset(self):
        ''' Returns only the Groups the User is allowed to delete '''
        return Group.objects.filter(owner=self.request.user) # Only Groups with the current User as their owner