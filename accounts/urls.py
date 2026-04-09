from django.urls import path
from .views import SendInitialPassword, LoginView, ChangePasswordView, ForgotPasswordView, ResetPasswordView

urlpatterns = [
    path('send-password/', SendInitialPassword.as_view()),
    path('login/', LoginView.as_view()),
    path('change_password/', ChangePasswordView.as_view()),
    path('forgot_password/', ForgotPasswordView.as_view()),
    path('reset_password/<uuid:token>/', ResetPasswordView.as_view()),
]