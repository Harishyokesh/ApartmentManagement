from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import CustomUser, Flat, MaintenanceBill, Complaint, Visitor, Notice, Event

class CustomUserAdmin(UserAdmin):
    model = CustomUser
    list_display = ['username', 'email', 'role', 'phone_number', 'flat_number', 'is_staff']
    fieldsets = UserAdmin.fieldsets + (
        ('Apartment Info', {'fields': ('role', 'phone_number', 'flat_number')}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ('Apartment Info', {'fields': ('role', 'phone_number', 'flat_number')}),
    )

admin.site.register(CustomUser, CustomUserAdmin)
admin.site.register(Flat)
admin.site.register(MaintenanceBill)
admin.site.register(Complaint)
admin.site.register(Visitor)
admin.site.register(Notice)
admin.site.register(Event)
