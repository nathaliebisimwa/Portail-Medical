from django.contrib import admin
from .models import Patient, Dossier, Document


@admin.register(Patient)
class PatientAdmin(admin.ModelAdmin):
    list_display = ('user', 'date_of_birth', 'blood_type', 'emergency_contact')


@admin.register(Dossier)
class DossierAdmin(admin.ModelAdmin):
    list_display = ('id', 'patient', 'created_at', 'updated_at')
    list_filter = ('created_at',)


@admin.register(Document)
class DocumentAdmin(admin.ModelAdmin):
    list_display = ('id', 'dossier', 'uploaded_by', 'description', 'uploaded_at')