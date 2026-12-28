from django.urls import include, path

from core.views import home, password_reset_page


urlpatterns = [
	path("", home, name="home"),
	path("password-reset/confirm/", password_reset_page, name="password-reset-page"),
	path("api/", include("core.api_urls")),
]