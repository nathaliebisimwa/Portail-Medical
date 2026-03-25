from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.views import View
from django.views.generic import CreateView, UpdateView
from django.contrib.auth import login, update_session_auth_hash
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib import messages
from .forms import PatientRegistrationForm, ProfilePhotoForm, CustomPasswordChangeForm
from records.models import Patient


class RegisterView(CreateView):
    form_class = PatientRegistrationForm
    template_name = 'accounts/register.html'
    success_url = reverse_lazy('dashboard_redirect')

    def dispatch(self, request, *args, **kwargs):
        if request.user.is_authenticated:
            return redirect('dashboard_redirect')
        return super().dispatch(request, *args, **kwargs)

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        if self.request.method in ('POST', 'PUT'):
            kwargs['files'] = self.request.FILES
        return kwargs

    def form_valid(self, form):
        response = super().form_valid(form)
        Patient.objects.get_or_create(user=self.object)
        login(self.request, self.object)
        messages.success(self.request, f"Bienvenue {self.object.first_name} ! Compte créé avec succès.")
        return response

    def form_invalid(self, form):
        messages.error(self.request, "Erreur lors de l'inscription. Corrigez les champs ci-dessous.")
        return super().form_invalid(form)


class ProfilePhotoUpdateView(LoginRequiredMixin, UpdateView):
    form_class = ProfilePhotoForm
    template_name = 'accounts/update_photo.html'

    def get_object(self):
        return self.request.user

    def get_success_url(self):
        if self.request.user.is_doctor:
            return reverse_lazy('dashboard_doctor')
        return reverse_lazy('dashboard_patient')

    def form_valid(self, form):
        messages.success(self.request, "Photo de profil mise à jour.")
        return super().form_valid(form)

    def form_invalid(self, form):
        messages.error(self.request, "Erreur lors de l'upload de la photo.")
        return super().form_invalid(form)


class PasswordChangeView(LoginRequiredMixin, View):
    def get(self, request):
        form = CustomPasswordChangeForm(user=request.user)
        return self._render(request, form)

    def post(self, request):
        form = CustomPasswordChangeForm(user=request.user, data=request.POST)
        if form.is_valid():
            form.save()
            # Garder l'utilisateur connecté après le changement
            update_session_auth_hash(request, form.user)
            messages.success(request, "Mot de passe modifié avec succès !")
            if request.user.is_doctor:
                return redirect('dashboard_doctor')
            return redirect('dashboard_patient')
        else:
            messages.error(request, "Erreur lors du changement de mot de passe.")
            return self._render(request, form)

    def _render(self, request, form):
        from django.shortcuts import render
        return render(request, 'accounts/change_password.html', {'form': form})


class DashboardRedirectView(LoginRequiredMixin, View):
    def get(self, request):
        if request.user.is_doctor:
            return redirect('dashboard_doctor')
        return redirect('dashboard_patient')