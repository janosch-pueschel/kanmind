from django.urls import path

from user_auth.api.views import RegistrationView

urlpatterns = [path("registration/", RegistrationView.as_view())]
