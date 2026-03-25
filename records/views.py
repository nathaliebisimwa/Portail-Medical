import string
import random

from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse_lazy, reverse
from django.views.generic import ListView, DetailView, CreateView, UpdateView, TemplateView, View, FormView
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib.auth import authenticate
from django.contrib import messages

from accounts.models import CustomUser
from .models import Patient, Dossier, Document
from .forms import PatientProfileForm, CreatePatientForm, DossierForm, DossierEditForm, DocumentForm


# ──────────────── UTILITAIRES ────────────────

def generate_password(length=10):
    """Génère un mot de passe lisible et fiable"""
    lower = string.ascii_lowercase
    upper = string.ascii_uppercase
    digits = string.digits
    pwd = [
        random.choice(upper),
        random.choice(lower),
        random.choice(digits),
    ]
    remaining = lower + upper + digits
    pwd += random.choices(remaining, k=length - 3)
    random.shuffle(pwd)
    return ''.join(pwd)


def generate_username(first_name, last_name):
    base = f"{first_name.lower().strip()}.{last_name.lower().strip()}"
    base = ''.join(c for c in base if c.isalnum() or c == '.')
    if not base:
        base = 'patient'
    username = base
    counter = 1
    while CustomUser.objects.filter(username=username).exists():
        username = f"{base}{counter}"
        counter += 1
    return username


# ──────────────── MIXINS ────────────────

class DoctorRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    def test_func(self):
        return self.request.user.is_doctor

    def handle_no_permission(self):
        messages.error(self.request, "Accès réservé aux médecins.")
        return redirect('dashboard_redirect')


class PatientRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    def test_func(self):
        return self.request.user.is_patient

    def handle_no_permission(self):
        messages.error(self.request, "Accès réservé aux patients.")
        return redirect('dashboard_redirect')


# ──────────────── PATIENT VIEWS ────────────────

class DashboardPatientView(PatientRequiredMixin, TemplateView):
    template_name = 'records/dashboard_patient.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        patient, created = Patient.objects.get_or_create(user=self.request.user)
        if created:
            messages.info(self.request, "Votre profil patient a été créé. Pensez à le compléter.")
        ctx['patient'] = patient
        ctx['dossiers'] = patient.dossiers.all()
        ctx['profile_form'] = PatientProfileForm(instance=patient)
        return ctx


class PatientProfileUpdateView(PatientRequiredMixin, UpdateView):
    model = Patient
    form_class = PatientProfileForm
    success_url = reverse_lazy('dashboard_patient')

    def get_object(self, queryset=None):
        patient, _ = Patient.objects.get_or_create(user=self.request.user)
        return patient

    def form_valid(self, form):
        messages.success(self.request, "Profil mis à jour.")
        return super().form_valid(form)

    def form_invalid(self, form):
        messages.error(self.request, "Erreur lors de la mise à jour.")
        return redirect('dashboard_patient')


class PatientDossierDetailView(PatientRequiredMixin, DetailView):
    model = Dossier
    template_name = 'records/dossier_detail.html'
    context_object_name = 'dossier'

    def get_queryset(self):
        return Dossier.objects.filter(patient__user=self.request.user)


# ──────────────── DOCTOR — CRÉER PATIENT ────────────────

class PatientCreateView(DoctorRequiredMixin, FormView):
    template_name = 'records/create_patient.html'
    form_class = CreatePatientForm

    def form_valid(self, form):
        d = form.cleaned_data
        username = generate_username(d['first_name'], d['last_name'])
        password = generate_password()

        user = CustomUser(
            username=username,
            email=d['email'],
            first_name=d['first_name'],
            last_name=d['last_name'],
            phone=d.get('phone', ''),
            user_type='patient',
        )
        user.set_password(password)
        user.save()

        # Vérification immédiate
        test = authenticate(username=username, password=password)
        if test is None:
            user.delete()
            messages.error(self.request, "Erreur technique lors de la création. Réessayez.")
            return redirect('patient_create')

        if d.get('profile_photo'):
            user.profile_photo = d['profile_photo']
            user.save()

        patient, _ = Patient.objects.get_or_create(user=user)
        patient.date_of_birth = d.get('date_of_birth')
        patient.blood_type = d.get('blood_type', '')
        patient.emergency_contact = d.get('emergency_contact', '')
        patient.save()

        self.request.session['created_patient_id'] = user.pk
        self.request.session['created_patient_pwd'] = password

        return redirect('patient_created')

    def form_invalid(self, form):
        messages.error(self.request, "Erreur lors de la création. Vérifiez les champs.")
        return super().form_invalid(form)


class PatientCreatedView(DoctorRequiredMixin, TemplateView):
    template_name = 'records/patient_created.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        patient_id = self.request.session.get('created_patient_id')
        password = self.request.session.get('created_patient_pwd')

        if patient_id and password:
            ctx['created_user'] = get_object_or_404(CustomUser, pk=patient_id)
            ctx['generated_password'] = password
        else:
            ctx['created_user'] = None
            ctx['generated_password'] = None

        return ctx


class RegeneratePasswordView(DoctorRequiredMixin, View):
    def post(self, request, pk):
        user = get_object_or_404(CustomUser, pk=pk, user_type='patient')
        password = generate_password()
        user.set_password(password)
        user.save()

        # Vérification
        test = authenticate(username=user.username, password=password)
        if test is None:
            messages.error(request, "Erreur lors de la régénération. Réessayez.")
            return redirect('patient_list')

        request.session['created_patient_id'] = user.pk
        request.session['created_patient_pwd'] = password

        messages.success(request, f"Nouveau mot de passe généré pour {user.get_full_name()}.")
        return redirect('patient_created')


# ──────────────── DOCTOR VIEWS ────────────────

class DashboardDoctorView(DoctorRequiredMixin, TemplateView):
    template_name = 'records/dashboard_doctor.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['patients'] = Patient.objects.select_related('user').all()
        ctx['recent_dossiers'] = Dossier.objects.select_related('patient', 'patient__user').all()[:10]
        ctx['total_patients'] = Patient.objects.count()
        ctx['total_dossiers'] = Dossier.objects.count()
        ctx['total_documents'] = Document.objects.count()
        return ctx


class PatientListView(DoctorRequiredMixin, ListView):
    model = Patient
    template_name = 'records/patient_list.html'
    context_object_name = 'patients'

    def get_queryset(self):
        qs = Patient.objects.select_related('user').all()
        search = self.request.GET.get('search', '').strip()
        if search:
            from django.db.models import Q
            qs = qs.filter(
                Q(user__first_name__icontains=search) |
                Q(user__last_name__icontains=search) |
                Q(user__username__icontains=search) |
                Q(user__email__icontains=search)
            )
        return qs


class PatientDossiersView(DoctorRequiredMixin, DetailView):
    model = Patient
    template_name = 'records/patient_dossiers.html'
    context_object_name = 'patient'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['dossiers'] = self.object.dossiers.all()
        return ctx


class DossierCreateView(DoctorRequiredMixin, CreateView):
    model = Dossier
    form_class = DossierForm
    template_name = 'records/dossier_form.html'

    def get_initial(self):
        initial = super().get_initial()
        patient_id = self.request.GET.get('patient')
        if patient_id:
            initial['patient'] = patient_id
        return initial

    def form_valid(self, form):
        messages.success(self.request, "Dossier créé avec succès.")
        return super().form_valid(form)

    def form_invalid(self, form):
        messages.error(self.request, "Erreur lors de la création du dossier.")
        return super().form_invalid(form)

    def get_success_url(self):
        return reverse('doctor_dossier_detail', kwargs={'pk': self.object.pk})


class DoctorDossierDetailView(DoctorRequiredMixin, DetailView):
    model = Dossier
    template_name = 'records/dossier_detail.html'
    context_object_name = 'dossier'


class DossierUpdateView(DoctorRequiredMixin, UpdateView):
    model = Dossier
    form_class = DossierEditForm
    template_name = 'records/dossier_form.html'

    def form_valid(self, form):
        messages.success(self.request, "Dossier mis à jour.")
        return super().form_valid(form)

    def form_invalid(self, form):
        messages.error(self.request, "Erreur lors de la mise à jour.")
        return super().form_invalid(form)

    def get_success_url(self):
        return reverse('doctor_dossier_detail', kwargs={'pk': self.object.pk})


class DocumentUploadView(DoctorRequiredMixin, CreateView):
    model = Document
    form_class = DocumentForm
    template_name = 'records/upload_document.html'

    def dispatch(self, request, *args, **kwargs):
        self.dossier = get_object_or_404(Dossier, pk=kwargs['dossier_pk'])
        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['dossier'] = self.dossier
        return ctx

    def form_valid(self, form):
        form.instance.dossier = self.dossier
        form.instance.uploaded_by = self.request.user
        messages.success(self.request, "Document uploadé.")
        return super().form_valid(form)

    def form_invalid(self, form):
        messages.error(self.request, "Erreur lors de l'upload.")
        return super().form_invalid(form)

    def get_success_url(self):
        return reverse('doctor_dossier_detail', kwargs={'pk': self.dossier.pk})