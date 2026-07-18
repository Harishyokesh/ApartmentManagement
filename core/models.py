from django.db import models
from django.contrib.auth.models import AbstractUser

class CustomUser(AbstractUser):
    ROLE_CHOICES = (
        ('admin', 'Admin'),
        ('resident', 'Resident'),
    )
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='resident')
    phone_number = models.CharField(max_length=15, blank=True, null=True)
    flat_number = models.CharField(max_length=20, blank=True, null=True)

    def __str__(self):
        return f"{self.username} ({self.get_role_display()})"

class Flat(models.Model):
    STATUS_CHOICES = (
        ('occupied', 'Occupied'),
        ('vacant', 'Vacant'),
        ('maintenance', 'Under Maintenance'),
    )
    flat_number = models.CharField(max_length=20, unique=True)
    block_name = models.CharField(max_length=10, blank=True, null=True)
    floor = models.IntegerField(blank=True, null=True)
    status = models.CharField(max_length=15, choices=STATUS_CHOICES, default='vacant')

    def __str__(self):
        return f"Flat {self.flat_number} - {self.get_status_display()}"

class MaintenanceBill(models.Model):
    STATUS_CHOICES = (
        ('pending', 'Pending'),
        ('paid', 'Paid'),
    )
    resident = models.ForeignKey(
        CustomUser, 
        on_delete=models.CASCADE, 
        limit_choices_to={'role': 'resident'}, 
        related_name='maintenance_bills'
    )
    title = models.CharField(max_length=100)
    month = models.CharField(max_length=20, default="January")
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    due_date = models.DateField()
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='pending')
    payment_date = models.DateTimeField(null=True, blank=True)
    transaction_id = models.CharField(max_length=100, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.title} - {self.resident.username} - {self.get_status_display()}"

class Complaint(models.Model):
    CATEGORY_CHOICES = (
        ('plumbing', 'Plumbing'),
        ('electrical', 'Electrical'),
        ('security', 'Security'),
        ('cleaning', 'Cleaning'),
        ('other', 'Other'),
    )
    STATUS_CHOICES = (
        ('pending', 'Pending'),
        ('in_progress', 'In Progress'),
        ('resolved', 'Resolved'),
    )
    resident = models.ForeignKey(
        CustomUser, 
        on_delete=models.CASCADE, 
        limit_choices_to={'role': 'resident'}, 
        related_name='complaints'
    )
    title = models.CharField(max_length=150)
    description = models.TextField()
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES, default='other')
    status = models.CharField(max_length=15, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Complaint: {self.title} ({self.get_status_display()})"

class Visitor(models.Model):
    name = models.CharField(max_length=100)
    phone_number = models.CharField(max_length=15)
    flat_number = models.CharField(max_length=20)
    purpose = models.CharField(max_length=255)
    entry_time = models.DateTimeField(auto_now_add=True)
    exit_time = models.DateTimeField(null=True, blank=True)
    added_by = models.ForeignKey(
        CustomUser, 
        on_delete=models.SET_NULL, 
        null=True, 
        related_name='visitors_added'
    )

    def __str__(self):
        return f"Visitor: {self.name} visiting Flat {self.flat_number}"

class Notice(models.Model):
    title = models.CharField(max_length=150)
    content = models.TextField()
    created_by = models.ForeignKey(
        CustomUser, 
        on_delete=models.CASCADE, 
        limit_choices_to={'role': 'admin'}, 
        related_name='notices'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.title

class Event(models.Model):
    title = models.CharField(max_length=150)
    description = models.TextField()
    event_date = models.DateTimeField()
    venue = models.CharField(max_length=100)
    organized_by = models.ForeignKey(
        CustomUser, 
        on_delete=models.CASCADE, 
        related_name='events_organized'
    )
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Event: {self.title} on {self.event_date.strftime('%Y-%m-%d %H:%M')}"
