from django.urls import path
from .views import EmployeeRegistrationView, LoginView

urlpatterns = [

                        path("register/", EmployeeRegistrationView.as_view(), name="register"),
                        path("login/", LoginView.as_view(), name="login"),
        # path("logout/", Logout)

              ]       