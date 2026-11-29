from django.shortcuts import render, redirect
from django.http import JsonResponse
from django.http.response import HttpResponse

from django.contrib.auth import authenticate, login, get_user_model, logout
from django.contrib.auth.models import User

from django.views.decorators.cache import never_cache

User = get_user_model()


def articles(request):
    context = {
        "page_name": "Статьи",
    }
    return render(request, "articles.html", context)


@never_cache
def login_admin(request):
    if request.method == "POST":
        user = authenticate(
            request,
            username=request.POST.get("name", "").strip(),
            password=request.POST.get("password", ""),
        )
        if user is None:
            return JsonResponse({"error": "Неверный логин или пароль"}, status=401)
        login(request, user)
        return JsonResponse({"redirect": "/"})

    if request.user.is_authenticated:
        return redirect("/")
    return render(request, "login.html", {"page_title": "Вход"})

def user_logout(request) -> HttpResponse:
    logout(request)
    return redirect("/")

def about_author(request) -> HttpResponse:
    context = {
        "page_name" : 'Об авторе'
    }
    return render(request, "about_author.html", context)

def post_article(request) -> HttpResponse:
    context = {
        "page_name":"Выложить статьи"
    }
    
    return render (request, "post_article.html", context)