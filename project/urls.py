''' Clemens Li | cl750@bu.edu | URLs'''
from django.urls import path
from django.conf import settings
from django.contrib.auth import views as auth_views
from .views import *

urlpatterns = [
    path(r"", GroupListView.as_view(), name="group_list"),
    path("groups/<int:pk>/", GroupDetailView.as_view(), name="group"),
    path("groups/create/", CreateGroupView.as_view(), name="create_group"),
    path("groups/<int:pk>/update/", UpdateGroupView.as_view(), name="update_group"),
    path("groups/<int:pk>/leave/", LeaveGroupView.as_view(), name="leave_group"),
    path("groups/<int:pk>/delete/", DeleteGroupView.as_view(), name="delete_group"),
    path("groups/invite/<uuid:invite_code>/", InviteGroupView.as_view(), name="group_invite"),
    path("transactions/", TransactionListView.as_view(), name="transaction_list"),
    path("transactions/<int:pk>/", TransactionDetailView.as_view(), name="transaction"),
    path("transactions/create/", CreateTransactionView.as_view(), name="create_transaction"),
    path("transactions/<int:pk>/update/", UpdateTransactionView.as_view(), name="update_transaction"),
    path("profile/", ProfileDetailView.as_view(), name="profile"),
    path("profile/update/", UpdateProfileView.as_view(), name="update_profile"),
    path("profile/delete/", DeleteProfileView.as_view(), name="delete_profile"),

    # Authentication URLs
    path("signup/", SignUpView.as_view(template_name="project/signup.html"), name="signup"),
    path("login/", ProjectLoginView.as_view(template_name="project/login.html", redirect_authenticated_user=True), name="login"), # so that any logged in User can't access the login page
    path("logout/", auth_views.LogoutView.as_view(next_page="logout_confirm"), name="logout"),
    path("logout_confirm/", TemplateView.as_view(template_name="project/logout_confirm.html"), name="logout_confirm"),
]