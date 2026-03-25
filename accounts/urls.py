from django.urls import path
from django.contrib.auth.views import LoginView, LogoutView
from .views import RegisterView, DashboardRedirectView, ProfilePhotoUpdateView, PasswordChangeView

urlpatterns = [
    path('', DashboardRedirectView.as_view(), name='dashboard_redirect'),
    path('login/', LoginView.as_view(
        template_name='accounts/login.html',
        redirect_authenticated_user=True,
    ), name='login'),
    path('logout/', LogoutView.as_view(), name='logout'),
    path('register/', RegisterView.as_view(), name='register'),
    path('profile/photo/', ProfilePhotoUpdateView.as_view(), name='update_photo'),
    path('profile/password/', PasswordChangeView.as_view(), name='change_password'),
]