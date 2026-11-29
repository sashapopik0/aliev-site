from django.shortcuts import render, redirect
from django.http import JsonResponse
from django.http.response import HttpResponse
from django.contrib.auth.views import redirect_to_login

from django.contrib.auth import authenticate, login, get_user_model, logout
from .services import create_article_from_docx, ArticleError

from django.views.decorators.cache import never_cache

from .models import Article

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

def post_article(request):
    # login_required тут не подходит: для fetch он отдаёт HTML страницы входа,
    # и в JS снова получится ошибка «<!DOCTYPE ... is not valid JSON»
    if not request.user.is_authenticated:
        if request.method == "POST":
            return JsonResponse({"created": [], "errors": ["Сессия истекла, войдите заново"]}, status=401)
        return redirect_to_login(request.get_full_path())

    if request.method == "POST":
        files = request.FILES.getlist("userfile")
        if not files:
            return JsonResponse({"created": [], "errors": ["Выберите файл"]}, status=400)

        created, errors = [], []
        for uploaded in files:
            try:
                article = create_article_from_docx(uploaded)
            except ArticleError as error:
                errors.append(f"{uploaded.name}: {error}")
            else:
                created.append(article.title)

        status = 200 if created else 400
        return JsonResponse({"created": created, "errors": errors}, status=status)

    return render(request, "post_article.html", {"page_title": "Выложить статью"})