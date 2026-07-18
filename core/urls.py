from django.urls import path
from . import views

urlpatterns = [
    # Dashboard, Profile, & Reports
    path('', views.DashboardView.as_view(), name='dashboard'),
    path('profile/', views.UserProfileView.as_view(), name='profile'),
    path('reports/', views.ReportExportView.as_view(), name='report_view'),

    # Auth
    path('login/', views.UserLoginView.as_view(), name='login'),
    path('logout/', views.UserLogoutView.as_view(), name='logout'),
    path('register/', views.RegisterView.as_view(), name='register'),

    # Residents (Admin Only CRUD)
    path('residents/', views.ResidentListView.as_view(), name='resident_list'),
    path('residents/add/', views.ResidentCreateView.as_view(), name='resident_add'),
    path('residents/<int:pk>/', views.ResidentDetailView.as_view(), name='resident_detail'),
    path('residents/<int:pk>/edit/', views.ResidentUpdateView.as_view(), name='resident_edit'),
    path('residents/<int:pk>/delete/', views.ResidentDeleteView.as_view(), name='resident_delete'),

    # Maintenance Management
    path('maintenance/', views.MaintenanceListView.as_view(), name='maintenance_list'),
    path('maintenance/add/', views.MaintenanceCreateView.as_view(), name='maintenance_add'),
    path('maintenance/<int:pk>/', views.MaintenanceDetailView.as_view(), name='maintenance_detail'),
    path('maintenance/<int:pk>/edit/', views.MaintenanceUpdateView.as_view(), name='maintenance_edit'),
    path('maintenance/<int:pk>/delete/', views.MaintenanceDeleteView.as_view(), name='maintenance_delete'),

    # Complaint Management
    path('complaints/', views.ComplaintListView.as_view(), name='complaint_list'),
    path('complaints/add/', views.ComplaintCreateView.as_view(), name='complaint_add'),
    path('complaints/<int:pk>/', views.ComplaintDetailView.as_view(), name='complaint_detail'),
    path('complaints/<int:pk>/status/', views.ComplaintStatusUpdateView.as_view(), name='complaint_status'),

    # Visitor Management
    path('visitors/', views.VisitorListView.as_view(), name='visitor_list'),
    path('visitors/add/', views.VisitorCreateView.as_view(), name='visitor_add'),
    path('visitors/<int:pk>/checkout/', views.VisitorCheckoutView.as_view(), name='visitor_checkout'),

    # Notice Board (Announcements)
    path('notices/', views.NoticeListView.as_view(), name='notice_list'),
    path('notices/add/', views.NoticeCreateView.as_view(), name='notice_add'),
    path('notices/<int:pk>/edit/', views.NoticeUpdateView.as_view(), name='notice_edit'),
    path('notices/<int:pk>/delete/', views.NoticeDeleteView.as_view(), name='notice_delete'),

    # Event Management
    path('events/', views.EventListView.as_view(), name='event_list'),
    path('events/add/', views.EventCreateView.as_view(), name='event_add'),
    path('events/<int:pk>/edit/', views.EventUpdateView.as_view(), name='event_edit'),
    path('events/<int:pk>/delete/', views.EventDeleteView.as_view(), name='event_delete'),
]
