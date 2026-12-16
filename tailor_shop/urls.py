from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("services/", views.services, name="services"),
    path("shirts/", views.shirts, name="shirts"),
    path("shirts/<slug:slug>/", views.shirt_detail, name="shirt_detail"),
    path("contact/", views.contact, name="contact"),
]
