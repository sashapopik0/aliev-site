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
# он создаётся. Чтобы сбросить пароль существующего пользователя, добавьте ADMIN_RESET=1,
# перезапустите проект, а потом удалите ADMIN_RESET и ADMIN_PASSWORD из переменных.
username = os.environ.get("ADMIN_USERNAME")
password = os.environ.get("ADMIN_PASSWORD")
if username and password:
    from django.contrib.auth import get_user_model

    User = get_user_model()
    user, created = User.objects.get_or_create(username=username)
    if created or os.environ.get("ADMIN_RESET") == "1":
        user.set_password(password)
        user.is_staff = True
        user.is_superuser = True
        user.is_active = True
        user.save()
        print("Пользователь создан:" if created else "Пароль обновлён:", username, flush=True)
    else:
        print("Пользователь уже существует:", username, flush=True)
else:
    print("ADMIN_USERNAME или ADMIN_PASSWORD не заданы, пользователь не создаётся", flush=True)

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