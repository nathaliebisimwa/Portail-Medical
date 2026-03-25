from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import CustomUser
from records.models import Patient


@receiver(post_save, sender=CustomUser)
def create_patient_profile(sender, instance, created, **kwargs):
    """Crée automatiquement un profil Patient quand un utilisateur patient est créé"""
    if created and instance.is_patient:
        Patient.objects.get_or_create(user=instance)