from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from django.db.models.signals import post_save
from django.dispatch import receiver


class Task(models.Model):
    title = models.CharField(max_length=200, verbose_name="Название")
    description = models.TextField(verbose_name="Описание")
    answer = models.CharField(max_length=100, verbose_name="Ответ")
    difficulty = models.IntegerField(default=1, verbose_name="Сложность (очки)")

    def __str__(self):
        return self.title


class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    rating = models.IntegerField(default=1000)

    # Настройки таймера
    timer_enabled = models.BooleanField(default=True)
    time_limit = models.IntegerField(default=30)  # Лимит в минутах

    # Статистика
    tasks_solved = models.IntegerField(default=0)
    tasks_attempted = models.IntegerField(default=0)
    total_solve_time = models.FloatField(default=0)  # в секундах
    last_active_date = models.DateField(default=timezone.now)
    active_days_count = models.IntegerField(default=1)

    def accuracy(self):
        if self.tasks_attempted == 0: return 0
        return round((self.tasks_solved / self.tasks_attempted) * 100, 1)

    def average_speed(self):
        if self.tasks_solved == 0: return 0
        return round(self.total_solve_time / self.tasks_solved, 1)

    def __str__(self):
        return f"Профиль {self.user.username}"


@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        Profile.objects.create(user=instance)


class Match(models.Model):
    player1 = models.ForeignKey(User, on_delete=models.CASCADE, related_name='matches_as_p1')
    player2 = models.ForeignKey(User, on_delete=models.CASCADE, related_name='matches_as_p2', null=True, blank=True)
    task = models.ForeignKey(Task, on_delete=models.SET_NULL, null=True)
    winner = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='matches_won')
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)