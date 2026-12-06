
from django.urls import path
from . import views


urlpatterns = [
    path(
        '',
        views.monthly_budget,
        name='monthly_budget'
    ),
]
