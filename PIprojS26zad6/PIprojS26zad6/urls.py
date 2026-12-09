"""
URL configuration for PIprojS26zad6 project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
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
from django.urls import path, include
from asystent_sesji import views

urlpatterns = [
    path('admin/', admin.site.urls),
    path("accounts/", include("django.contrib.auth.urls")),
    path("accounts/profile/", views.userProfile, name="profile"),
    path("accounts/register/", views.userRegister, name="register"),

    path('time/', views.current_datetime, name="time"),
    path('kalendarz/', views.kalendarz, name="kalendarz"),
    #porada nie bedzie w url jednak chyba
    #path('porada/', views.porada),
    path('przesad/', views.przesad, name="przesad"),

    path('examform/', views.examForm, name="examForm"),

    path('', views.index, name="index"),

    path('api/randomporada/', views.apiRandomPorada, name="api/randomporada"),
    path('api/randomprzesad/', views.apiRandomPrzesad, name="api/randomprzesad"),
    path('api/przesady/', views.apiPrzesady, name="api/przesady"),
    path('api/egzaminy/', views.apiEgzaminy, name="api/egzaminy"), #get i post w view
    path('api/egzaminy/<int:examId>/', views.apiEgzaminyId, name="api/egzaminy/id"), #patch i delete z id

    path('events/', views.eventList, name="events"),
    path('event/<int:event_id>/', views.eventDetail , name="eventDetail"),
    path('event/<int:event_id>/comment/', views.commentAdd, name="commentAdd"),
    path('event/<int:event_id>/vote/', views.eventVote, name="eventVote"),
    path('comment/<int:comment_id>/vote/', views.commentVote, name="commentVote"),
    path('event/<int:event_id>/assign/', views.eventAssignToggle, name="eventAssign"),
    
]
