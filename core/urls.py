from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("kitchens/<slug:slug>/", views.restaurant_detail, name="restaurant_detail"),
    path("profile/", views.profile, name="profile"),
    path("profile/info/", views.profile_info, name="profile_info"),
    path("profile/wallet/", views.profile_wallet, name="profile_wallet"),
    path(
        "profile/subscriptions/",
        views.profile_subscriptions,
        name="profile_subscriptions",
    ),
    path("profile/skips/", views.profile_skips, name="profile_skips"),
    path(
        "profile/preferences/",
        views.profile_preferences,
        name="profile_preferences",
    ),
    path("profile/schedule/", views.profile_schedule, name="profile_schedule"),
]
