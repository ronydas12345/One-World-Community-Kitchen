"""oneworld URL Configuration

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/4.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
from .views import *

urlpatterns = [
    path('admin/', admin.site.urls, name = "admin"),
    path("", home, name = "home"),
    path("login/", signin, name = "login"),
    path("logout/", signout, name = "logout"),
    path("signup/", signup, name = "signup"),
    path("events/<int:id>/", event_details, name = "event_details"),
    path("apply/", apply_enrollment, name = "apply_enrollment"),
    path("cancel/", cancel_enrollment, name = "cancel_enrollment"),
    path("my_enrollments", my_enrollments, name = "my_enrollments"),
    path("apply_delivery", apply_delivery, name = "apply_delivery"),
    path("calendar/", index, name = "calendar"),
    path("donate/<int:event_id>/", donate, name = "donate_by_id"),
    path("donate/", donate, name = "donate"),
    path("support/", request_support, name = "support"), # listing page
    path("support/request/", request_submit, name = "request"), # form + submit
    path("support/resolve/", resolve_request, name = "resolve"), # resolve
    path("support/decline/", decline_request, name = "decline"), # decline
]
