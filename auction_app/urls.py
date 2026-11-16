# myapp/urls.py

from django.urls import path
from . import views
from django.conf.urls.static import static
from django.conf import settings

urlpatterns = [

    path('signup/',views.signupView.as_view(), name="signup_page"),
    path('login/',views.loginView.as_view(), name="login_page"),
    path('logout/',views.loginView.as_view(), name="logout_page"),


]+ static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)


if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

