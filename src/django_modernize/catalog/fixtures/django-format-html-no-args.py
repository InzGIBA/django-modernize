#//@ python: 3.10
#//@ django: 5.0
from django.utils.html import format_html

badge = format_html("<span class='badge'>new</span>")  #~ django-format-html-no-args
title = format_html("<h1>{}</h1>", title)
