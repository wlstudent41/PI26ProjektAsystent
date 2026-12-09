from django.contrib import admin
from . import models

# Register your models here.
admin.site.register(models.Egzamin)
admin.site.register(models.Porada)
admin.site.register(models.Przesad)

admin.site.register(models.Comment)
admin.site.register(models.Event)