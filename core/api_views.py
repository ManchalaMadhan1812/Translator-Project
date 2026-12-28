import logging
from urllib.parse import urlencode

from django.contrib.auth import authenticate
from django.contrib.auth.models import User
from django.contrib.auth.tokens import default_token_generator
from django.conf import settings
from django.core.mail import send_mail
from django.utils.encoding import force_bytes, force_str
from django.utils.http import urlsafe_base64_decode, urlsafe_base64_encode
from django.urls import reverse
from rest_framework import status
from rest_framework.authtoken.models import Token
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import TranslationHistory
from .serializers import RegisterSerializer, TranslationHistorySerializer
from .views import LANGUAGES, translate_text


logger = logging.getLogger(__name__)


class RegisterApi(APIView):
    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        token, _ = Token.objects.get_or_create(user=user)
        return Response({"token": token.key, "username": user.username}, status=201)


class LanguagesApi(APIView):
    def get(self, request):
        return Response([{"code": code, "name": name} for name, code in LANGUAGES.items()])


class LoginApi(APIView):
    def post(self, request):
        user = authenticate(username=request.data.get("username"), password=request.data.get("password"))
        if not user:
            return Response({"detail": "Invalid username or password."}, status=status.HTTP_401_UNAUTHORIZED)
        token, _ = Token.objects.get_or_create(user=user)
        return Response({"token": token.key, "username": user.username})


class LogoutApi(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        try:
            request.user.auth_token.delete()
        except Exception:
            pass
        return Response({"detail": "Signed out successfully."})


class PasswordResetRequestApi(APIView):
    def post(self, request):
        email = str(request.data.get("email", "")).strip()
        user = User.objects.filter(email__iexact=email, is_active=True).exclude(email="").first() if email else None
        response = {"detail": "If an account uses that email, reset instructions have been created."}
        if user:
            uid = urlsafe_base64_encode(force_bytes(user.pk))
            token = default_token_generator.make_token(user)
            # Build reset URL pointing to the Netlify frontend, not the backend
            frontend_base = settings.FRONTEND_URL.rstrip("/")
            reset_url = f"{frontend_base}/?uid={uid}&token={token}"
            try:
                send_mail(
                    "Reset your Lingo password",
                    f"Use this link to choose a new password. The link can only be used once:\n\n{reset_url}",
                    settings.DEFAULT_FROM_EMAIL,
                    [user.email],
                )
            except Exception:
                logger.exception("Password reset email delivery failed")
            if settings.DEBUG:
                response["reset_uid"] = uid
                response["reset_token"] = token
        return Response(response)


class PasswordResetConfirmApi(APIView):
    def post(self, request):
        try:
            user = User.objects.get(pk=force_str(urlsafe_base64_decode(request.data.get("uid", ""))))
        except (User.DoesNotExist, TypeError, ValueError, OverflowError):
            return Response({"detail": "Invalid or expired reset link."}, status=400)
        if not default_token_generator.check_token(user, request.data.get("token", "")):
            return Response({"detail": "Invalid or expired reset link."}, status=400)
        password = str(request.data.get("new_password", ""))
        if len(password) < 8:
            return Response({"detail": "Password must contain at least 8 characters."}, status=400)
        user.set_password(password)
        user.save(update_fields=["password"])
        Token.objects.filter(user=user).delete()
        return Response({"detail": "Password reset successfully. Please sign in again."})


class TranslateApi(APIView):
    def post(self, request):
        source = request.data.get("source", "en")
        target = request.data.get("target", "es")
        source_text = str(request.data.get("text", "")).strip()
        # Accept a pre-computed translation from the Netlify function (avoids double API call)
        pre_translated = str(request.data.get("translation", "")).strip()

        if source not in LANGUAGES.values() or target not in LANGUAGES.values():
            return Response({"detail": "Choose valid source and target languages."}, status=400)
        if not source_text:
            return Response({"detail": "Text is required."}, status=400)

        translated = pre_translated if pre_translated else translate_text(source_text, source, target)

        if request.user.is_authenticated:
            TranslationHistory.objects.create(
                user=request.user,
                source_language=source,
                target_language=target,
                source_text=source_text,
                translated_text=translated,
            )
        return Response({"source": source, "target": target, "text": source_text, "translation": translated})


class HistoryListApi(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        history = TranslationHistory.objects.filter(user=request.user)
        return Response(TranslationHistorySerializer(history, many=True).data)


class HistoryDetailApi(APIView):
    permission_classes = [IsAuthenticated]

    def delete(self, request, pk):
        deleted, _ = TranslationHistory.objects.filter(user=request.user, pk=pk).delete()
        if not deleted:
            return Response(status=404)
        return Response(status=204)
