from django.urls import path
from .views import articles, delete_article, login_admin, user_logout, about_author, post_article

urlpatterns = [
    path("", articles, name="articles"),
    path("login/", login_admin, name="login"),
    path('logout/', user_logout, name="logout"),
    path("about-author/", about_author, name="about-author"),
    path("post-article/", post_article, name="post-article"),
    path("articles/<int:pk>/delete/", delete_article, name="delete-article"),
]
