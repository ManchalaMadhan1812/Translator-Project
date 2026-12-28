from django.urls import path

from .api_views import (
    HistoryDetailApi,
    HistoryListApi,
    LanguagesApi,
    LoginApi,
    LogoutApi,
    PasswordResetConfirmApi,
    PasswordResetRequestApi,
    RegisterApi,
    TranslateApi,
)


urlpatterns = [
    path("languages/", LanguagesApi.as_view(), name="api-languages"),
    path("register/", RegisterApi.as_view(), name="api-register"),
    path("login/", LoginApi.as_view(), name="api-login"),
    path("logout/", LogoutApi.as_view(), name="api-logout"),
    path("password-reset/", PasswordResetRequestApi.as_view(), name="api-password-reset"),
    path("password-reset/confirm/", PasswordResetConfirmApi.as_view(), name="api-password-reset-confirm"),
    path("translate/", TranslateApi.as_view(), name="api-translate"),
    path("history/", HistoryListApi.as_view(), name="api-history"),
    path("history/<int:pk>/", HistoryDetailApi.as_view(), name="api-history-detail"),
]
