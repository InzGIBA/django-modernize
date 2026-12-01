from django.utils.html import format_html
from django.utils.safestring import mark_safe

badge = mark_safe("<span class='badge'>new</span>")
title = format_html("<h1>{}</h1>", title)
