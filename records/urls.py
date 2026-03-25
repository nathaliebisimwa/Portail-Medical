from django.urls import path
from . import views

urlpatterns = [
    # Patient
    path('patient/dashboard/', views.DashboardPatientView.as_view(), name='dashboard_patient'),
    path('patient/profile/update/', views.PatientProfileUpdateView.as_view(), name='patient_profile_update'),
    path('patient/dossier/<int:pk>/', views.PatientDossierDetailView.as_view(), name='patient_dossier_detail'),

    # Doctor
    path('doctor/dashboard/', views.DashboardDoctorView.as_view(), name='dashboard_doctor'),
    path('doctor/patients/', views.PatientListView.as_view(), name='patient_list'),
    path('doctor/patient/create/', views.PatientCreateView.as_view(), name='patient_create'),
    path('doctor/patient/created/', views.PatientCreatedView.as_view(), name='patient_created'),
    path('doctor/patient/<int:pk>/reset-password/', views.RegeneratePasswordView.as_view(), name='regenerate_password'),
    path('doctor/patient/<int:pk>/dossiers/', views.PatientDossiersView.as_view(), name='patient_dossiers'),
    path('doctor/dossier/create/', views.DossierCreateView.as_view(), name='dossier_create'),
    path('doctor/dossier/<int:pk>/', views.DoctorDossierDetailView.as_view(), name='doctor_dossier_detail'),
    path('doctor/dossier/<int:pk>/edit/', views.DossierUpdateView.as_view(), name='dossier_update'),
    path('doctor/dossier/<int:dossier_pk>/upload/', views.DocumentUploadView.as_view(), name='upload_document'),
]