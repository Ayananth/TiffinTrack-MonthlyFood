from datetime import time
from zoneinfo import ZoneInfo

from django.shortcuts import render
from django.utils import timezone

IST = ZoneInfo("Asia/Kolkata")


# Dummy active meals from the user's subscriptions
ACTIVE_MEALS = [
    {
        "key": "breakfast",
        "meal": "Breakfast",
        "kitchen": "Amma's Kitchen",
        "kitchen_slug": "ammas-kitchen",
        "plan": "Breakfast only",
        "item": "Idli (3 pcs) with sambar & chutney",
        "window": "7:30–9:00 AM",
        "fulfillment": "Restaurant pickup",
        "refund": 40,
        "cutoff_label": "Previous night, 9:00 PM",
        "delivery_end": time(9, 0),
    },
    {
        "key": "lunch",
        "meal": "Lunch",
        "kitchen": "Amma's Kitchen",
        "kitchen_slug": "ammas-kitchen",
        "plan": "Lunch + Dinner",
        "item": "Sambar rice + poriyal + appalam + curd",
        "window": "12:00–1:30 PM",
        "fulfillment": "Home delivery",
        "refund": 60,
        "cutoff_label": "Same day, 9:00 AM",
        "delivery_end": time(13, 30),
    },
    {
        "key": "dinner",
        "meal": "Dinner",
        "kitchen": "Amma's Kitchen",
        "kitchen_slug": "ammas-kitchen",
        "plan": "Lunch + Dinner",
        "item": "Chapati (3) with mixed vegetable curry",
        "window": "7:00–8:30 PM",
        "fulfillment": "Home delivery",
        "refund": 55,
        "cutoff_label": "Same day, 3:00 PM",
        "delivery_end": time(20, 30),
    },
]


def _upcoming_delivery(now=None):
    """Pick the next subscribed meal still due today, else tomorrow's first meal."""
    now = now or timezone.now().astimezone(IST)
    current = now.time()

    for meal in ACTIVE_MEALS:
        if current < meal["delivery_end"]:
            upcoming = dict(meal)
            upcoming["when_label"] = "Today"
            upcoming["can_skip"] = True
            return upcoming

    upcoming = dict(ACTIVE_MEALS[0])
    upcoming["when_label"] = "Tomorrow"
    upcoming["can_skip"] = True
    return upcoming


def home(request):
    return render(request, "core/home.html")


def restaurant_detail(request, slug):
    return render(request, "core/restaurant_detail.html", {"slug": slug})


def profile(request):
    now = timezone.now().astimezone(IST)
    return render(
        request,
        "core/profile.html",
        {
            "profile_section": "dashboard",
            "upcoming": _upcoming_delivery(now),
            "now": now,
        },
    )


def profile_info(request):
    return render(request, "core/profile_info.html", {"profile_section": "info"})


def profile_wallet(request):
    return render(request, "core/profile_wallet.html", {"profile_section": "wallet"})


def profile_subscriptions(request):
    return render(
        request,
        "core/profile_subscriptions.html",
        {"profile_section": "subscriptions"},
    )


def profile_skips(request):
    return render(request, "core/profile_skips.html", {"profile_section": "skips"})


def profile_preferences(request):
    return render(
        request,
        "core/profile_preferences.html",
        {"profile_section": "preferences"},
    )
