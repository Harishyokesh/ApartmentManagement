from django.shortcuts import render, redirect, get_object_or_404
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView, TemplateView, View
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.views import LoginView
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.urls import reverse_lazy, reverse
from django.contrib import messages
from django.utils import timezone
from django.db.models import Q, Sum
from .models import CustomUser, Flat, MaintenanceBill, Complaint, Visitor, Notice, Event
from .forms import (
    UserRegisterForm, UserProfileForm, ResidentCreateForm, ResidentUpdateForm,
    MaintenanceBillForm, ComplaintForm, ComplaintStatusForm, VisitorForm, NoticeForm, EventForm
)

# Helper Mixin for Admin restriction
class AdminRequiredMixin(UserPassesTestMixin):
    def test_func(self):
        return self.request.user.is_authenticated and self.request.user.role == 'admin'

    def handle_no_permission(self):
        messages.error(self.request, "Access denied. Admin privileges required.")
        return redirect('dashboard')


# ==========================================
# 1. Authentication Views
# ==========================================
class RegisterView(CreateView):
    model = CustomUser
    form_class = UserRegisterForm
    template_name = 'registration/register.html'
    success_url = reverse_lazy('login')

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, "Registration successful! You can now log in.")
        return response


class UserLoginView(LoginView):
    template_name = 'registration/login.html'
    redirect_authenticated_user = True

    def get_success_url(self):
        messages.success(self.request, f"Welcome back, {self.request.user.username}!")
        return reverse('dashboard')


class UserLogoutView(View):
    def get(self, request):
        logout(request)
        messages.success(request, "You have been logged out successfully.")
        return redirect('login')

    def post(self, request):
        logout(request)
        messages.success(request, "You have been logged out successfully.")
        return redirect('login')


class UserProfileView(LoginRequiredMixin, UpdateView):
    model = CustomUser
    form_class = UserProfileForm
    template_name = 'core/profile.html'
    success_url = reverse_lazy('profile')

    def get_object(self, queryset=None):
        return self.request.user

    def form_valid(self, form):
        messages.success(self.request, "Profile updated successfully.")
        return super().form_valid(form)


# ==========================================
# 2. Dashboard & Reports
# ==========================================
class DashboardView(LoginRequiredMixin, TemplateView):
    template_name = 'core/dashboard.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user

        if user.role == 'admin':
            # Count details
            context['total_residents'] = CustomUser.objects.filter(role='resident').count()
            context['total_flats'] = Flat.objects.count()
            context['occupied_flats'] = Flat.objects.filter(status='occupied').count()
            context['vacant_flats'] = Flat.objects.filter(status='vacant').count()
            
            # Maintenance financial overview
            context['total_bills_count'] = MaintenanceBill.objects.count()
            context['total_collection'] = MaintenanceBill.objects.aggregate(Sum('amount'))['amount__sum'] or 0
            context['paid_collection'] = MaintenanceBill.objects.filter(status='paid').aggregate(Sum('amount'))['amount__sum'] or 0
            context['pending_collection'] = MaintenanceBill.objects.filter(status='pending').aggregate(Sum('amount'))['amount__sum'] or 0
            
            # Action items lists
            context['pending_complaints'] = Complaint.objects.filter(status='pending').order_by('-created_at')[:5]
            context['active_notices'] = Notice.objects.filter(is_active=True).order_by('-created_at')[:5]
            context['recent_visitors'] = Visitor.objects.all().order_by('-entry_time')[:5]
            context['upcoming_events'] = Event.objects.filter(event_date__gte=timezone.now()).order_by('event_date')[:5]
        else:
            # Resident metrics
            context['my_bills_pending'] = MaintenanceBill.objects.filter(resident=user, status='pending').order_by('-due_date')
            context['my_bills_paid'] = MaintenanceBill.objects.filter(resident=user, status='paid').order_by('-payment_date')[:5]
            context['my_complaints'] = Complaint.objects.filter(resident=user).order_by('-created_at')[:5]
            
            # Community updates
            context['active_notices'] = Notice.objects.filter(is_active=True).order_by('-created_at')[:5]
            context['upcoming_events'] = Event.objects.filter(event_date__gte=timezone.now()).order_by('event_date')[:5]

        return context


class ReportExportView(LoginRequiredMixin, AdminRequiredMixin, TemplateView):
    template_name = 'core/reports/report_view.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['residents'] = CustomUser.objects.filter(role='resident').order_by('flat_number')
        
        # Financial summary
        all_bills = MaintenanceBill.objects.all()
        context['total_collection'] = all_bills.aggregate(Sum('amount'))['amount__sum'] or 0
        context['paid_collection'] = all_bills.filter(status='paid').aggregate(Sum('amount'))['amount__sum'] or 0
        context['pending_collection'] = all_bills.filter(status='pending').aggregate(Sum('amount'))['amount__sum'] or 0
        
        context['maintenance_bills'] = all_bills.order_by('-due_date')
        context['complaints'] = Complaint.objects.all().order_by('-created_at')
        context['visitors'] = Visitor.objects.all().order_by('-entry_time')
        context['generation_time'] = timezone.now()
        return context


# ==========================================
# 3. Resident Management Views (Admin Only)
# ==========================================
class ResidentListView(LoginRequiredMixin, AdminRequiredMixin, ListView):
    model = CustomUser
    template_name = 'core/residents/resident_list.html'
    context_object_name = 'residents'
    paginate_by = 10

    def get_queryset(self):
        queryset = CustomUser.objects.filter(role='resident').order_by('username')
        q = self.request.GET.get('q')
        if q:
            queryset = queryset.filter(
                Q(username__icontains=q) |
                Q(first_name__icontains=q) |
                Q(last_name__icontains=q) |
                Q(phone_number__icontains=q) |
                Q(flat_number__icontains=q)
            )
        return queryset


class ResidentDetailView(LoginRequiredMixin, AdminRequiredMixin, DetailView):
    model = CustomUser
    template_name = 'core/residents/resident_detail.html'
    context_object_name = 'resident'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        resident = self.get_object()
        context['maintenance_bills'] = MaintenanceBill.objects.filter(resident=resident).order_by('-due_date')
        context['complaints'] = Complaint.objects.filter(resident=resident).order_by('-created_at')
        return context


class ResidentCreateView(LoginRequiredMixin, AdminRequiredMixin, CreateView):
    model = CustomUser
    form_class = ResidentCreateForm
    template_name = 'core/residents/resident_form.html'
    success_url = reverse_lazy('resident_list')

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, f"Resident account '{self.object.username}' created successfully.")
        return response


class ResidentUpdateView(LoginRequiredMixin, AdminRequiredMixin, UpdateView):
    model = CustomUser
    form_class = ResidentUpdateForm
    template_name = 'core/residents/resident_form.html'
    success_url = reverse_lazy('resident_list')

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, f"Resident '{self.object.username}' updated successfully.")
        return response


class ResidentDeleteView(LoginRequiredMixin, AdminRequiredMixin, DeleteView):
    model = CustomUser
    template_name = 'core/residents/resident_confirm_delete.html'
    success_url = reverse_lazy('resident_list')

    def form_valid(self, form):
        messages.success(self.request, "Resident deleted successfully.")
        return super().form_valid(form)


# ==========================================
# 4. Maintenance Management Views
# ==========================================
class MaintenanceListView(LoginRequiredMixin, ListView):
    model = MaintenanceBill
    template_name = 'core/maintenance/maintenance_list.html'
    context_object_name = 'bills'
    paginate_by = 10

    def get_queryset(self):
        user = self.request.user
        if user.role == 'admin':
            queryset = MaintenanceBill.objects.all()
        else:
            queryset = MaintenanceBill.objects.filter(resident=user)

        q = self.request.GET.get('q')
        status = self.request.GET.get('status')

        if q:
            queryset = queryset.filter(
                Q(resident__first_name__icontains=q) |
                Q(resident__last_name__icontains=q) |
                Q(resident__flat_number__icontains=q) |
                Q(month__icontains=q) |
                Q(title__icontains=q)
            )

        if status:
            queryset = queryset.filter(status=status)

        return queryset.order_by('-due_date')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        if user.role == 'admin':
            all_bills = MaintenanceBill.objects.all()
        else:
            all_bills = MaintenanceBill.objects.filter(resident=user)

        context['total_collection'] = all_bills.aggregate(Sum('amount'))['amount__sum'] or 0
        context['total_paid'] = all_bills.filter(status='paid').aggregate(Sum('amount'))['amount__sum'] or 0
        context['total_pending'] = all_bills.filter(status='pending').aggregate(Sum('amount'))['amount__sum'] or 0
        return context


class MaintenanceDetailView(LoginRequiredMixin, DetailView):
    model = MaintenanceBill
    template_name = 'core/maintenance/maintenance_detail.html'
    context_object_name = 'bill'

    def get_queryset(self):
        user = self.request.user
        if user.role == 'admin':
            return MaintenanceBill.objects.all()
        return MaintenanceBill.objects.filter(resident=user)


class MaintenanceCreateView(LoginRequiredMixin, AdminRequiredMixin, CreateView):
    model = MaintenanceBill
    form_class = MaintenanceBillForm
    template_name = 'core/maintenance/maintenance_form.html'
    success_url = reverse_lazy('maintenance_list')

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, "Maintenance bill generated successfully.")
        return response


class MaintenanceUpdateView(LoginRequiredMixin, AdminRequiredMixin, UpdateView):
    model = MaintenanceBill
    form_class = MaintenanceBillForm
    template_name = 'core/maintenance/maintenance_form.html'
    success_url = reverse_lazy('maintenance_list')

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, "Maintenance bill updated successfully.")
        return response


class MaintenanceDeleteView(LoginRequiredMixin, AdminRequiredMixin, DeleteView):
    model = MaintenanceBill
    template_name = 'core/maintenance/maintenance_confirm_delete.html'
    success_url = reverse_lazy('maintenance_list')

    def form_valid(self, form):
        messages.success(self.request, "Maintenance bill deleted successfully.")
        return super().form_valid(form)


# ==========================================
# 5. Complaint Management Views
# ==========================================
class ComplaintListView(LoginRequiredMixin, ListView):
    model = Complaint
    template_name = 'core/complaints/complaint_list.html'
    context_object_name = 'complaints'
    paginate_by = 10

    def get_queryset(self):
        user = self.request.user
        if user.role == 'admin':
            queryset = Complaint.objects.all()
        else:
            queryset = Complaint.objects.filter(resident=user)

        category = self.request.GET.get('category')
        status = self.request.GET.get('status')

        if category:
            queryset = queryset.filter(category=category)
        if status:
            queryset = queryset.filter(status=status)

        return queryset.order_by('-created_at')


class ComplaintDetailView(LoginRequiredMixin, DetailView):
    model = Complaint
    template_name = 'core/complaints/complaint_detail.html'
    context_object_name = 'complaint'

    def get_queryset(self):
        user = self.request.user
        if user.role == 'admin':
            return Complaint.objects.all()
        return Complaint.objects.filter(resident=user)


class ComplaintCreateView(LoginRequiredMixin, CreateView):
    model = Complaint
    form_class = ComplaintForm
    template_name = 'core/complaints/complaint_form.html'
    success_url = reverse_lazy('complaint_list')

    def form_valid(self, form):
        form.instance.resident = self.request.user
        form.instance.status = 'pending'
        messages.success(self.request, "Complaint submitted successfully. We will address it shortly.")
        return super().form_valid(form)


class ComplaintStatusUpdateView(LoginRequiredMixin, AdminRequiredMixin, UpdateView):
    model = Complaint
    form_class = ComplaintStatusForm
    template_name = 'core/complaints/status_form.html'
    success_url = reverse_lazy('complaint_list')

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, f"Complaint status updated to {self.object.get_status_display()}.")
        return response


# ==========================================
# 6. Visitor Management Views
# ==========================================
class VisitorListView(LoginRequiredMixin, ListView):
    model = Visitor
    template_name = 'core/visitors/visitor_list.html'
    context_object_name = 'visitors'
    paginate_by = 10

    def get_queryset(self):
        user = self.request.user
        if user.role == 'admin':
            queryset = Visitor.objects.all()
        else:
            # Residents see visitors to their flat number
            queryset = Visitor.objects.filter(flat_number=user.flat_number) if user.flat_number else Visitor.objects.none()

        q = self.request.GET.get('q')
        if q:
            queryset = queryset.filter(
                Q(name__icontains=q) |
                Q(phone_number__icontains=q) |
                Q(flat_number__icontains=q) |
                Q(purpose__icontains=q)
            )

        return queryset.order_by('-entry_time')


class VisitorCreateView(LoginRequiredMixin, CreateView):
    model = Visitor
    form_class = VisitorForm
    template_name = 'core/visitors/visitor_form.html'
    success_url = reverse_lazy('visitor_list')

    def form_valid(self, form):
        form.instance.added_by = self.request.user
        response = super().form_valid(form)
        messages.success(self.request, "Visitor logged successfully.")
        return response


class VisitorCheckoutView(LoginRequiredMixin, View):
    def post(self, request, pk):
        visitor = get_object_or_404(Visitor, pk=pk)
        visitor.exit_time = timezone.now()
        visitor.save()
        messages.success(request, f"Visitor {visitor.name} checked out.")
        return redirect('visitor_list')


# ==========================================
# 7. Notice Board Views
# ==========================================
class NoticeListView(LoginRequiredMixin, ListView):
    model = Notice
    template_name = 'core/notices/notice_list.html'
    context_object_name = 'notices'
    paginate_by = 10

    def get_queryset(self):
        user = self.request.user
        if user.role == 'admin':
            return Notice.objects.all().order_by('-created_at')
        return Notice.objects.filter(is_active=True).order_by('-created_at')


class NoticeCreateView(LoginRequiredMixin, AdminRequiredMixin, CreateView):
    model = Notice
    form_class = NoticeForm
    template_name = 'core/notices/notice_form.html'
    success_url = reverse_lazy('notice_list')

    def form_valid(self, form):
        form.instance.created_by = self.request.user
        response = super().form_valid(form)
        messages.success(self.request, "Announcement notice posted successfully.")
        return response


class NoticeUpdateView(LoginRequiredMixin, AdminRequiredMixin, UpdateView):
    model = Notice
    form_class = NoticeForm
    template_name = 'core/notices/notice_form.html'
    success_url = reverse_lazy('notice_list')

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, "Notice updated successfully.")
        return response


class NoticeDeleteView(LoginRequiredMixin, AdminRequiredMixin, DeleteView):
    model = Notice
    template_name = 'core/notices/notice_confirm_delete.html'
    success_url = reverse_lazy('notice_list')

    def form_valid(self, form):
        messages.success(self.request, "Notice removed successfully.")
        return super().form_valid(form)


# ==========================================
# 8. Event Management Views
# ==========================================
class EventListView(LoginRequiredMixin, ListView):
    model = Event
    template_name = 'core/events/event_list.html'
    context_object_name = 'events'
    paginate_by = 10

    def get_queryset(self):
        # List upcoming first, then past
        return Event.objects.all().order_by('event_date')


class EventCreateView(LoginRequiredMixin, AdminRequiredMixin, CreateView):
    model = Event
    form_class = EventForm
    template_name = 'core/events/event_form.html'
    success_url = reverse_lazy('event_list')

    def form_valid(self, form):
        form.instance.organized_by = self.request.user
        response = super().form_valid(form)
        messages.success(self.request, "Event scheduled successfully.")
        return response


class EventUpdateView(LoginRequiredMixin, AdminRequiredMixin, UpdateView):
    model = Event
    form_class = EventForm
    template_name = 'core/events/event_form.html'
    success_url = reverse_lazy('event_list')

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, "Event details updated successfully.")
        return response


class EventDeleteView(LoginRequiredMixin, AdminRequiredMixin, DeleteView):
    model = Event
    template_name = 'core/events/event_confirm_delete.html'
    success_url = reverse_lazy('event_list')

    def form_valid(self, form):
        messages.success(self.request, "Event cancelled successfully.")
        return super().form_valid(form)
