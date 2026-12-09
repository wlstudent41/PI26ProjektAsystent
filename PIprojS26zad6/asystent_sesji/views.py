from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse
from django.http import JsonResponse
from django.template import loader
#loader.get_template('myfirst.html')
import datetime
import json
from django.core import serializers
import random

from django.views.decorators.http import require_POST
from django.contrib.auth.decorators import login_required
#if not logged in redirect to /
#@login_required(login_url='/') 

from django.contrib.auth.models import User
from django.contrib.auth import login
from django.contrib.auth.forms import AuthenticationForm

from django.db.models import Sum

from . import models

from .forms import RegistrationForm


# Create your views here.
def current_datetime(request):
    now = datetime.datetime.now()
    html = "<html lang=\"pl\"><body>It is now %s.</body></html>" % now
    return HttpResponse(html)

def kalendarz(request):
    return render(request, "kalendarz.html")
    #return HttpResponse("to jest kalendarz")

def przesad(request):
    context = {
        'przesady' : models.Przesad.objects.all().values(),
    }
    return render(request, "przesady.html", context)

def index(request):
    return render(request, "index.html")

def examForm(request):
    #if in the url there is ?id=<id>, you edit that resource (and can delete it)
    #if its absent, youre making a new one

    examId = request.GET.get("id")
    
    examData = None
    if examId:
        examData = models.Egzamin.objects.filter(id=examId).first()
        if examData is None:
            return redirect("examForm")

    return render(request, "formExam.html", {"examData" : examData})

def eventList(request):
    events = models.Event.objects.annotate(score=Sum("votes__value")).order_by("-date")

    return render(request, "events.html", {
        "events": events
    })

def eventDetail(request, event_id):
    event = get_object_or_404(models.Event, id=event_id)

    event.score = event.votes.aggregate(total=Sum("value"))["total"] or 0

    comments = event.comments.all().order_by("-created_at")

    for comment in comments:
        comment.score = comment.votes.aggregate(total=Sum("value"))["total"] or 0

    return render(request, "event.html", {
        "event": event,
        "comments": comments,
    })

@login_required
@require_POST
def commentAdd(request, event_id):
    event = get_object_or_404(models.Event, id=event_id)

    content = request.POST.get("content", "").strip()

    if content:
        models.Comment.objects.create(event=event, author=request.user, content=content)

    return redirect("eventDetail", event_id=event.id)

@login_required
@require_POST
def eventVote(request, event_id):
    event = get_object_or_404(models.Event, id=event_id)

    value = request.POST.get("value")

    if value not in ["1", "-1"]:
        return redirect("eventDetail", event_id=event.id)
    
    models.EventVote.objects.update_or_create(event=event, user=request.user, defaults={"value":int(value)})

    return redirect("eventDetail", event_id=event.id)

@login_required
@require_POST
def commentVote(request, comment_id):
    comment = get_object_or_404(models.Comment, id=comment_id)

    value = request.POST.get("value")

    if value not in ["1", "-1"]:
        return redirect("eventDetail", event_id=comment.event.id)

    models.CommentVote.objects.update_or_create(comment=comment, user=request.user, defaults={"value":int(value)})

    return redirect("eventDetail", event_id=comment.event.id)

@login_required
@require_POST
def eventAssignToggle(request, event_id):
    event = get_object_or_404(models.Event, id=event_id)

    if event.assigned_users.filter(id=request.user.id).exists():
        event.assigned_users.remove(request.user)
    else:
        event.assigned_users.add(request.user)

    return redirect("eventDetail", event_id=event.id)

def userProfile(request):
    if request.method == "GET":
        return render (request, "profile.html")

def userRegister(request):
    if request.method == 'POST':
        form = RegistrationForm(request.POST)

        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('profile')

    else:
        form = RegistrationForm()

    return render(request, 'register.html', {'form': form})

def userLogin(request):
    if request.method == "POST":
        form = AuthenticationForm(data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect("index")
    else:
        form = AuthenticationForm()

    return render(request, "login.html", {"form":form})

# zwraca jedna losowa porade
def apiRandomPorada(request):
    lastIndex  = models.Porada.objects.count() - 1
    if lastIndex < 0:
        return JsonResponse("Brak porad w bazie", safe=False)
    
    randIndex = random.randint(0, lastIndex)

    allPoradas = models.Porada.objects.all().values()
    porada = allPoradas[randIndex]
    
    return JsonResponse(porada, safe=False)

# zwraca jeden losowy przesad
def apiRandomPrzesad(request):
    lastIndex = models.Przesad.objects.count() - 1
    if lastIndex < 0:
        return JsonResponse("Brak przesadow w bazie", safe=False)

    randIndex = random.randint(0, lastIndex)

    allPrzesady = models.Przesad.objects.all().values()
    przesad = allPrzesady[randIndex]

    return JsonResponse(przesad, safe=False)

# zwraca wszystkie przesady
def apiPrzesady(request):
    if request.method != "GET":
        return JsonResponse(False, safe=False)

    allPrzesady = models.Przesad.objects.all().values()

    return JsonResponse(list(allPrzesady), safe=False)

#do debugowania
from django.views.decorators.csrf import csrf_exempt
@csrf_exempt
# get zwraca liste egzaminow posortowana po dacie (najpierw najblizsze, potem dalsze)
# post tworzy nowy egzamin w bazie
# patch edytuje obecny
def apiEgzaminy(request):
    print("REQUEST EGZAMINY: " + request.method)
    if request.method == "GET":
        egzaminObjects = models.Egzamin.objects.all()

        #opcjonalne parametry do filtrowania egzaminow
        filterPrzedmiot = request.GET.get("przedmiot", "").strip()
        if filterPrzedmiot != "":
            egzaminObjects = egzaminObjects.filter(przedmiot__icontains=filterPrzedmiot)
        
        filterMiejsce = request.GET.get("miejsce", "").strip()
        if filterMiejsce != "":
            egzaminObjects = egzaminObjects.filter(miejsce__icontains=filterMiejsce)

        filterTyp = request.GET.get("typ", "").strip()
        if filterTyp != "":
            egzaminObjects = egzaminObjects.filter(typ__icontains=filterTyp)

        # - od najnowszego, bez - od najstarszego
        egzaminObjects = egzaminObjects.order_by("-data")

        egzamins = list(egzaminObjects.values())
        print(egzamins)
        
        return JsonResponse(egzamins, safe=False)

    if request.method == "POST":
        if request.content_type == "application/json": #obsluga danych dla json
            dane = json.loads(request.body)
        elif request.content_type == "application/x-www-form-urlencoded": #obsluga danych dla url encoded
            dane = request.POST
        else:
            print("NIEOBSLUGIWANY CONTENT-TYPE: " + request.content_type)
            return JsonResponse(False, safe=False) # nie obslugujemy innych sry bye
        
        
        ePrzedmiot = dane.get("przedmiot", "programowanie internetowe")
        eData = dane.get("data", datetime.date.today())
        eGodzina = dane.get("godzina", datetime.datetime.now().time())
        eMiejsce = dane.get("miejsce", "tu i teraz")
        eTyp = dane.get("typ", "pisemny")

        print(ePrzedmiot, eData, eGodzina, eMiejsce, eTyp)

        nowyEgzamin = models.Egzamin(przedmiot=ePrzedmiot,data=eData,godzina=eGodzina,miejsce=eMiejsce,typ=eTyp)
        nowyEgzamin.save()

        return JsonResponse(True, safe=False)

def apiEgzaminyId(request, examId):
    print("REQUEST EGZAMINY ID: " + request.method)

    egzamin = get_object_or_404(models.Egzamin, id=examId)

    if request.method == "PATCH":
        try:
            dane = json.loads(request.body)
        except:
            return JsonResponse({"error": "Nieprawidłowy JSON"}, status=400)

        for field in ["przedmiot", "data", "godzina", "miejsce", "typ"]:
            if field in dane:
                setattr(egzamin, field, dane[field])

        egzamin.save()

        return JsonResponse({"success":True, "message": "Egzamin został zaktualizowany"})
    if request.method == "DELETE":
        egzamin.delete()

        return JsonResponse({"success":True, "message":"Egzamin został usunięty"})