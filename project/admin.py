''' Clemens Li | cl750@bu.edu | Admin (Registration of Models) '''
from django.contrib import admin

# Register your models here.
from .models import *
admin.site.register(Profile)
admin.site.register(Group)
admin.site.register(Membership)
admin.site.register(Transaction)