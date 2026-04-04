"""
URL configuration for resumes app
"""

from django.urls import path
from . import views

app_name = 'resumes'

urlpatterns = [
    path(
        '',
        views.ResumeDashboardView.as_view(),
        name='dashboard'
    ),
    path(
        'upload/',
        views.ResumeUploadView.as_view(),
        name='upload'
    ),
    path(
        'reanalyze/<int:pk>/',
        views.reanalyze_resume_view,
        name='reanalyze'
    ),
    path(
        'reanalyze-all/',
        views.reanalyze_all_view,
        name='reanalyze_all'
    ),
    path(
        'delete/<int:pk>/',
        views.delete_resume_view,
        name='delete'
    ),
]