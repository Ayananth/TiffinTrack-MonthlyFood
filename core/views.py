from django.shortcuts import render


def home(request):
    return render(request, "core/home.html")


def restaurant_detail(request, slug):
    return render(request, "core/restaurant_detail.html", {"slug": slug})
