from django.shortcuts import render, redirect
from django.http.response import HttpResponse

from django.contrib.auth import authenticate, login, get_user_model
from django.contrib.auth.models import User

User = get_user_model()

def articles(request):
    context = {
        "page_name": "Статьи",
    }
    return render(request, "articles.html", context)

def login_admin(request) -> HttpResponse:
    context = {
        "page_title" : 'Вход'
    }
    
    if request.method == 'POST':
        name = request.POST.get('name')
        password = request.POST.get('password')
        
        user = authenticate(username=name,password=password)
        if user is not None:
            login(request, user)
            return redirect('/')
        
    return render(request, "login.html", context)


