from django.db import models
from django.contrib.auth.models import User

# Create your models here.
class Egzamin(models.Model):
    przedmiot=models.CharField(max_length=200)
    data=models.DateField("Data egzaminu")
    godzina=models.TimeField("Godzina egzaminu")
    miejsce=models.CharField(max_length=1000)
    typ=models.CharField(max_length=200)
    
    def __str__(self):
        return self.przedmiot + "; " + self.typ + "; " + self.miejsce

class Porada(models.Model):
    tekst=models.CharField(max_length=1000)
    kategoria=models.CharField(max_length=200)

    def __str__(self):
        return self.tekst

class Przesad(models.Model):
    tekst=models.CharField(max_length=1000)
    opis=models.CharField(max_length=1000,verbose_name="Opis pochodzenia")

    def __str__(self):
        return self.tekst

class Event(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField()
    date = models.DateTimeField()

    creator = models.ForeignKey(User, on_delete=models.CASCADE, related_name="created_events")

    assigned_users = models.ManyToManyField(User, related_name="assigned_events", blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title

class EventVote(models.Model):
    event = models.ForeignKey(Event, on_delete=models.CASCADE, related_name="votes")

    user = models.ForeignKey(User, on_delete=models.CASCADE)
    value = models.IntegerField()

    class Meta:
        unique_together = ('event', 'user')

class Comment(models.Model):
    event = models.ForeignKey(Event, on_delete=models.CASCADE, related_name="comments")

    author = models.ForeignKey(User, on_delete=models.CASCADE)

    content = models.TextField()

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.content[:50]

class CommentVote(models.Model):
    comment = models.ForeignKey(Comment, on_delete=models.CASCADE, related_name="votes")
    user = models.ForeignKey(User, on_delete=models.CASCADE)

    value = models.IntegerField()

    class Meta:
        unique_together = ("comment", "user")

class Notification(models.Model):
    recipient = models.ForeignKey(User, on_delete=models.CASCADE, related_name="notifications")

    message = models.CharField(max_length=500)
    created_at = models.DateTimeField(auto_now_add=True)

    is_read = models.BooleanField(default=False)

    def __str__(self):
        return self.message