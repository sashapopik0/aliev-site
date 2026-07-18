from django.urls import path
from .views import articles, login_admin

urlpatterns = [
    path("", articles, name="articles"),
    path("login/", login_admin, name="login"),
]