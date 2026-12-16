from django.contrib import admin
from .models import UserProfile, Category, Book


admin.site.register(UserProfile)
admin.site.register(Category)
admin.site.register(Book)