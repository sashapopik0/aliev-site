from django.conf import settings
from django.db import migrations


def assign_legacy_articles_to_author(apps, schema_editor):
    app_label, model_name = settings.AUTH_USER_MODEL.split(".")
    User = apps.get_model(app_label, model_name)
    Article = apps.get_model("app", "Article")
    database = schema_editor.connection.alias

    users = User.objects.using(database)
    superusers = list(users.filter(is_superuser=True).order_by("pk")[:2])
    if len(superusers) == 1:
        author = superusers[0]
    elif users.count() == 1:
        author = users.first()
    else:
        return

    Article.objects.using(database).filter(author__isnull=True).update(author_id=author.pk)


class Migration(migrations.Migration):

    dependencies = [
        ("app", "0003_article_author"),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.RunPython(assign_legacy_articles_to_author, migrations.RunPython.noop),
    ]
