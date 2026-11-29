"""Запуск сайта на сервере: миграции, статика, первый пользователь, gunicorn."""

import os
import sys

import django
from django.core.management import call_command

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "server.settings")
django.setup()

call_command("migrate", interactive=False)
call_command("collectstatic", interactive=False, verbosity=0)

# Первый вход: если заданы ADMIN_USERNAME и ADMIN_PASSWORD, а такого пользователя ещё нет,
# он создаётся. После первого запуска удалите ADMIN_PASSWORD из переменных проекта.
username = os.environ.get("ADMIN_USERNAME")
password = os.environ.get("ADMIN_PASSWORD")
if username and password:
    from django.contrib.auth import get_user_model

    User = get_user_model()
    if not User.objects.filter(username=username).exists():
        User.objects.create_superuser(username=username, password=password)

# Один процесс с несколькими потоками: на тарифе с 512 МБ памяти надёжнее нескольких процессов.
os.execvp(
    sys.executable,
    [
        sys.executable, "-m", "gunicorn", "server.wsgi:application",
        "--bind", "0.0.0.0:8000",
        "--workers", "1",
        "--threads", "4",
        "--timeout", "60",
        "--access-logfile", "-",
    ],
)