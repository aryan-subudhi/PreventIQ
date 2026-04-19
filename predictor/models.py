from django.db import models
from django.contrib.auth.models import User


class HealthRecord(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)

    name = models.CharField(max_length=100)
    age = models.PositiveIntegerField()
    weight = models.FloatField()
    height = models.FloatField()
    sleep_hours = models.FloatField()
    exercise_days = models.PositiveIntegerField()
    stress_level = models.PositiveIntegerField()
    smoking = models.BooleanField(default=False)
    family_history = models.BooleanField(default=False)
    sugar_intake = models.PositiveIntegerField()

    bmi = models.FloatField(default=0)
    diabetes = models.PositiveIntegerField(default=0)
    bp = models.PositiveIntegerField(default=0)
    obesity = models.PositiveIntegerField(default=0)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name