from django.db import models
from django.conf import settings


class Patient(models.Model):
    BLOOD_TYPE_CHOICES = (
        ('A+', 'A+'), ('A-', 'A-'),
        ('B+', 'B+'), ('B-', 'B-'),
        ('AB+', 'AB+'), ('AB-', 'AB-'),
        ('O+', 'O+'), ('O-', 'O-'),
    )
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='patient_profile')
    date_of_birth = models.DateField(verbose_name="Date de naissance", null=True, blank=True)
    blood_type = models.CharField(max_length=3, choices=BLOOD_TYPE_CHOICES, blank=True, verbose_name="Groupe sanguin")
    emergency_contact = models.CharField(max_length=100, blank=True, verbose_name="Contact d'urgence")

    def __str__(self):
        return f"Patient: {self.user.get_full_name() or self.user.username}"

    class Meta:
        verbose_name = "Patient"
        verbose_name_plural = "Patients"


class Dossier(models.Model):
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name='dossiers')
    notes = models.TextField(verbose_name="Notes médicales", blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Dossier #{self.pk} - {self.patient}"

    class Meta:
        ordering = ['-updated_at']
        verbose_name = "Dossier médical"
        verbose_name_plural = "Dossiers médicaux"


class Document(models.Model):
    dossier = models.ForeignKey(Dossier, on_delete=models.CASCADE, related_name='documents')
    uploaded_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    file = models.FileField(upload_to='documents/%Y/%m/%d/', verbose_name="Fichier")
    description = models.CharField(max_length=255, blank=True, verbose_name="Description")
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Document: {self.description or self.file.name}"

    def filename(self):
        return self.file.name.split('/')[-1]

    class Meta:
        ordering = ['-uploaded_at']
        verbose_name = "Document"
        verbose_name_plural = "Documents"