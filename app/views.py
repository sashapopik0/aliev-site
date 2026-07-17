from django.shortcuts import render


def index(request):
    context = {
        "page_name": "Статьи",
    }
    return render(request, "index_page.html", context)
