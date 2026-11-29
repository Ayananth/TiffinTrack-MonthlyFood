from datetime import datetime, timedelta, time
from zoneinfo import ZoneInfo

from django.shortcuts import redirect, render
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
        "cutoff_previous_night": True,
        "cancel_cutoff": None,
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
        "cutoff_previous_night": False,
        "cancel_cutoff": time(9, 0),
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
        "cutoff_previous_night": False,
        "cancel_cutoff": time(15, 0),
        "delivery_end": time(20, 30),
    },
]


def _todays_deliveries(now=None):
    """All meals due today, with delivered / cancel+refund / cancel-no-refund state."""
    now = now or timezone.now().astimezone(IST)
    current = now.time()
    deliveries = []

    for meal in ACTIVE_MEALS:
        entry = dict(meal)
        if current >= meal["delivery_end"]:
            entry["status"] = "delivered"
            entry["status_label"] = "Delivered"
            entry["can_cancel"] = False
            entry["refund_available"] = False
        else:
            entry["can_cancel"] = True
            if meal["cutoff_previous_night"]:
                refund_ok = False
            else:
                refund_ok = current < meal["cancel_cutoff"]
            entry["refund_available"] = refund_ok
            if refund_ok:
                entry["status"] = "scheduled"
                entry["status_label"] = "Scheduled"
            else:
                entry["status"] = "past_cutoff"
                entry["status_label"] = "No refund available"
        deliveries.append(entry)

    return deliveries


def _next_delivery(now=None):
    """Next meal still due today, or tomorrow's first meal if today is done."""
    now = now or timezone.now().astimezone(IST)
    for entry in _todays_deliveries(now):
        if entry["status"] != "delivered":
            entry = dict(entry)
            entry["when_label"] = "Today"
            return entry

    tomorrow = (now + timedelta(days=1)).date()
    meals, _ = _meals_for_date(tomorrow, now)
    entry = dict(meals[0])
    entry["when_label"] = "Tomorrow"
    entry["status"] = "scheduled" if entry["refund_available"] else "past_cutoff"
    return entry


def _schedule_days(now=None, count=7):
    """Next `count` calendar days starting tomorrow (IST)."""
    now = now or timezone.now().astimezone(IST)
    start = (now + timedelta(days=1)).date()
    return [start + timedelta(days=i) for i in range(count)]


def _refund_available_for_date(meal, delivery_date, now):
    """Whether cancelling this meal on delivery_date still earns a refund."""
    if meal["cutoff_previous_night"]:
        cutoff_dt = datetime.combine(
            delivery_date - timedelta(days=1),
            time(21, 0),
            tzinfo=IST,
        )
    else:
        cutoff_dt = datetime.combine(
            delivery_date,
            meal["cancel_cutoff"],
            tzinfo=IST,
        )
    return now < cutoff_dt


def _meals_for_date(delivery_date, now=None):
    now = now or timezone.now().astimezone(IST)
    meals = []
    refund_total = 0
    for meal in ACTIVE_MEALS:
        entry = dict(meal)
        refund_ok = _refund_available_for_date(meal, delivery_date, now)
        entry["refund_available"] = refund_ok
        entry["can_cancel"] = True
        if refund_ok:
            entry["status"] = "scheduled"
            entry["status_label"] = "Refund available"
            refund_total += meal["refund"]
        else:
            entry["status"] = "past_cutoff"
            entry["status_label"] = "No refund available"
        meals.append(entry)
    return meals, refund_total


def home(request):
    now = timezone.now().astimezone(IST)
    return render(
        request,
        "core/home.html",
        {
            "next_delivery": _next_delivery(now),
            "now": now,
        },
    )


def restaurant_detail(request, slug):
    return render(request, "core/restaurant_detail.html", {"slug": slug})


def profile(request):
    now = timezone.now().astimezone(IST)
    return render(
        request,
        "core/profile.html",
        {
            "profile_section": "dashboard",
            "todays_deliveries": _todays_deliveries(now),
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


def profile_schedule(request):
    now = timezone.now().astimezone(IST)
    days = _schedule_days(now)
    selected = days[0]
    date_param = request.GET.get("date")
    if date_param:
        try:
            parsed = datetime.strptime(date_param, "%Y-%m-%d").date()
            if parsed in days:
                selected = parsed
        except ValueError:
            return redirect("profile_schedule")

    meals, refund_total = _meals_for_date(selected, now)
    day_options = [
        {
            "date": day,
            "iso": day.isoformat(),
            "label": day.strftime("%a"),
            "sublabel": day.strftime("%d %b"),
            "selected": day == selected,
        }
        for day in days
    ]

    return render(
        request,
        "core/profile_schedule.html",
        {
            "profile_section": "schedule",
            "now": now,
            "day_options": day_options,
            "selected_date": selected,
            "schedule_meals": meals,
            "day_refund_total": refund_total,
        },
    )
