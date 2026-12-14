from django.shortcuts import render, redirect
from django.http import HttpResponseForbidden, JsonResponse
from django.http.response import HttpResponse
from django.contrib.auth.views import redirect_to_login
from django.shortcuts import get_object_or_404
from django.urls import reverse
from django.utils.html import strip_tags
from django.views.decorators.http import require_POST
from urllib.parse import urlencode

from django.contrib.auth import authenticate, login, get_user_model, logout
from .services import create_article_from_docx, ArticleError

from django.views.decorators.cache import never_cache

from .models import Article

User = get_user_model()

ARTICLE_SORT_CHOICES = (
    ("newest", "Сначала новые"),
    ("oldest", "Сначала старые"),
    ("title_asc", "По названию: А—Я"),
    ("title_desc", "По названию: Я—А"),
)
VALID_ARTICLE_SORTS = {value for value, _label in ARTICLE_SORT_CHOICES}


def articles(request):
    search_query = request.GET.get("q", "").strip()[:100]
    sort_by = request.GET.get("sort", "newest")
    if sort_by not in VALID_ARTICLE_SORTS:
        sort_by = "newest"

    article_list = list(Article.objects.filter(is_published=True))
    if search_query:
        folded_query = search_query.casefold()
        article_list = [
            article
            for article in article_list
            if folded_query
            in f"{article.title} {strip_tags(article.content)}".casefold()
        ]

    if sort_by == "oldest":
        article_list.sort(key=lambda article: (article.created_at, article.pk))
    elif sort_by == "title_asc":
        article_list.sort(key=lambda article: article.title.casefold())
    elif sort_by == "title_desc":
        article_list.sort(key=lambda article: article.title.casefold(), reverse=True)
    else:
        article_list.sort(
            key=lambda article: (article.created_at, article.pk),
            reverse=True,
        )

    user = request.user
    for article in article_list:
        article.can_delete = user.is_authenticated and (
            article.author_id == user.pk
            or (article.author_id is None and user.is_superuser)
        )

    context = {
        "page_name": "Статьи",
        "articles": article_list,
        "search_query": search_query,
        "sort_by": sort_by,
        "sort_choices": ARTICLE_SORT_CHOICES,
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
                article = create_article_from_docx(uploaded, author=request.user)
            except ArticleError as error:
                errors.append(f"{uploaded.name}: {error}")
            else:
                created.append(article.title)

        status = 200 if created else 400
        return JsonResponse({"created": created, "errors": errors}, status=status)

    return render(request, "post_article.html", {"page_title": "Выложить статью"})


@require_POST
def delete_article(request, pk):
    if not request.user.is_authenticated:
        return redirect_to_login(request.get_full_path())

    article = get_object_or_404(Article, pk=pk)
    owns_article = article.author_id == request.user.pk
    owns_legacy_article = article.author_id is None and request.user.is_superuser
    if not (owns_article or owns_legacy_article):
        return HttpResponseForbidden("Вы не можете удалить эту статью.")

    article.delete()

    search_query = request.POST.get("q", "").strip()[:100]
    sort_by = request.POST.get("sort", "newest")
    if sort_by not in VALID_ARTICLE_SORTS:
        sort_by = "newest"
    query_string = urlencode({"q": search_query, "sort": sort_by})
    return redirect(f"{reverse('articles')}?{query_string}")
