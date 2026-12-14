import re
import zipfile
from pathlib import Path

import mammoth
import nh3

from .models import Article

MAX_SIZE = 10 * 1024 * 1024

ALLOWED_TAGS = {
    "p", "br", "strong", "em", "b", "i", "u",
    "h1", "h2", "h3", "h4",
    "ul", "ol", "li", "blockquote",
    "table", "thead", "tbody", "tr", "th", "td",
    "a", "sup", "sub",
}
ALLOWED_ATTRIBUTES = {"a": {"href"}}


class ArticleError(Exception):
    """Понятная пользователю причина, почему файл не принят."""


def title_from_filename(filename: str, max_length: int = 200) -> str:
    title = Path(filename).stem
    title = title.replace("_", " ")
    title = re.sub(r"\s*\(\d+\)$", "", title)
    title = re.sub(r"\s+", " ", title).strip()
    return title[:max_length] or "Без названия"


def docx_to_html(uploaded_file) -> str:
    try:
        result = mammoth.convert_to_html(uploaded_file)
    except Exception:
        raise ArticleError("не удалось прочитать файл")

    html = nh3.clean(
        result.value,
        tags=ALLOWED_TAGS,
        attributes=ALLOWED_ATTRIBUTES,
    )

    if not nh3.clean(html, tags=set()).strip():
        raise ArticleError("в файле нет текста")

    return html


def create_article_from_docx(uploaded_file, author) -> Article:
    if not uploaded_file.name.lower().endswith(".docx"):
        raise ArticleError("нужен файл .docx")

    if uploaded_file.size > MAX_SIZE:
        raise ArticleError("файл больше 10 МБ")

    if not zipfile.is_zipfile(uploaded_file):
        raise ArticleError("файл повреждён или это не docx")
    uploaded_file.seek(0)

    body_html = docx_to_html(uploaded_file)

    return Article.objects.create(
        title=title_from_filename(uploaded_file.name),
        content=body_html,
        author=author,
    )
