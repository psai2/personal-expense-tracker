
from django.urls import path
from . import views


urlpatterns = [

    path(
        '',
        views.expense_list,
        name='expense_list'
    ),

    path(
        'add/',
        views.add_expense,
        name='add_expense'
    ),

    path(
        'export/',
        views.export_expenses,
        name='export_expenses'
    ),

    path(
        '<int:pk>/edit/',
        views.edit_expense,
        name='edit_expense'
    ),

    path(
        '<int:pk>/delete/',
        views.delete_expense,
        name='delete_expense'
    ),

]
