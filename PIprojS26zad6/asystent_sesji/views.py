from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse
from django.http import JsonResponse
from django.template import loader
#loader.get_template('myfirst.html')
import datetime
import json
from django.core import serializers
import random

from . import models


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