from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.contrib.auth import authenticate
from .models import User, PasswordResetToken
from .serializers import UserSerializer, ChangePasswordSerializer, ForgotPasswordSerializer
from .utils import send_email
from django.utils import timezone
from datetime import timedelta
from django.contrib.auth import authenticate
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth.backends import ModelBackend
from django.contrib.auth import get_user_model



# . Admin sends initial password
class SendInitialPassword(APIView):
    def post(self, request):
        email = request.data.get('email')
        password = request.data.get('password', '123')  # default 123
        user, created = User.objects.get_or_create(email=email, username=email)
        user.set_password(password)
        user.save()

        subject = "Your Account Details"

        message = f"""
Welcome 🎊
Your account has been created successfully!
Your Password:{password}
Please login 

Thanks & Regards,
Our Team
"""

        send_email(email, subject, message)
        return Response({
            "status":202,
            "data":{  
            "message": "Password sent via email"}}, status=200)
        

# Login API
class LoginView(APIView):
    def post(self, request):
        email = request.data.get('email')
        password = request.data.get('password')

        # IMPORTANT (email login)
        user = authenticate(request, username=email, password=password)

        if user is not None:
            # JWT Token generate
            refresh = RefreshToken.for_user(user)

            return Response({
                "status": 200,
                "message": "Login successful",
                "data": {
                    "access_token": str(refresh.access_token),
                    "refresh_token": str(refresh),
                    "email": user.email
                }
            }, status=status.HTTP_200_OK)

        return Response({
            "error": "Invalid credentials"
        }, status=status.HTTP_400_BAD_REQUEST)


class ChangePasswordView(APIView):
    def post(self, request):
        serializer = ChangePasswordSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = request.user
        if not user.check_password(serializer.validated_data['old_password']):
            return Response({"error": "Old password incorrect"}, status=400)
        user.set_password(serializer.validated_data['new_password'])
        user.save()
        return Response({
            "status": 200,
            "message": "Password changed successfully",
            "data":{} }, status=200)

class ForgotPasswordView(APIView):
    def post(self, request):
        serializer = ForgotPasswordSerializer(data=request.data)
        serializer.is_valid(raise_exception=True) #check amial is valid formait or not 
        email = serializer.validated_data['email']
        try: # if email is not storde in db than ...
            user = User.objects.get(email=email)
        except User.DoesNotExist:
            return Response({"error": "User not found"}, status=404)

        token_obj = PasswordResetToken.objects.create(user=user) #UUID token generate
        reset_link = f"http://localhost:8000/accounts/reset-password/{token_obj.token}/"
        send_email(email, "Reset Your Password", f"Click here to reset password: {reset_link}")
        return Response({
            "status":202,
            "message": "Password reset link sent"}
            , status=200)

# Reset Password
class ResetPasswordView(APIView):
    def post(self, request, token):
        new_password = request.data.get('new_password')
        try:
            token_obj = PasswordResetToken.objects.get(token=token)  #id token is not store in db
        except PasswordResetToken.DoesNotExist:
            return Response({"error": "Invalid token"}, status=400)

        # check expiry
        if timezone.now() - token_obj.created_at > timedelta(minutes=60):
            return Response({"error": "Token expired"}, status=400)

        user = token_obj.user
        user.set_password(new_password)
        user.save() #set new password automatically 
        token_obj.delete() #token delete automatically 
        return Response({"message": "Password reset successfully"}, status=200)
