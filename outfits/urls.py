from django.urls import path
from . import views

app_name = 'outfits'

urlpatterns = [
    # /outfits/quiz/  — Take or retake the 5-question style quiz
    path('quiz/', views.quiz_view, name='quiz'),

    # /outfits/result/<uuid>/ — View AI-generated outfit recommendation
    path('result/<uuid:pk>/', views.result_view, name='result'),

    # /outfits/history/ — View all past AI outfit generations
    path('history/', views.history_view, name='history'),
]
