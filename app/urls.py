from django.urls import path
from .views import articles, login_admin, user_logout, about_author

urlpatterns = [
    path("", articles, name="articles"),
    path("login/", login_admin, name="login"),
    path('logout/', user_logout, name="logout"),
    path("about_author/", about_author, name="about_author")
]
