from django.shortcuts import render


def placeholder(request, title: str):
    return render(request, "core/placeholder.html", {"title": title})
