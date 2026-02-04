import json, random, time
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login as auth_login, logout as auth_logout
from django.http import JsonResponse
from django.utils import timezone
from .models import Task, Profile, Match


def index_page(request):
    return render(request, 'core/index.html')


@login_required
def profile_view(request):
    return render(request, 'core/profile.html')


@login_required
def toggle_timer(request):
    profile = request.user.profile
    profile.timer_enabled = not profile.timer_enabled
    profile.save()
    return redirect('profile')


@login_required
def update_timer_settings(request):
    if request.method == 'POST':
        minutes = request.POST.get('minutes')
        if minutes and minutes.isdigit():
            profile = request.user.profile
            profile.time_limit = int(minutes)
            profile.save()
    return redirect('profile')


@login_required
def solve_task(request, task_id):
    task = get_object_or_404(Task, id=task_id)
    profile = request.user.profile
    result = None
    if request.method == 'POST':
        profile.tasks_attempted += 1
        start_time = float(request.POST.get('start_time', time.time()))
        solve_duration = time.time() - start_time

        if request.POST.get('answer', '').strip().lower() == task.answer.lower():
            profile.tasks_solved += 1
            profile.rating += 10
            profile.total_solve_time += solve_duration
            result = 'correct'
        else:
            result = 'error'

        today = timezone.now().date()
        if profile.last_active_date < today:
            profile.active_days_count += 1
            profile.last_active_date = today
        profile.save()

    return render(request, 'core/solve_task.html', {
        'task': task, 'result': result, 'start_time': time.time()
    })


@login_required
def task_list(request):
    tasks = Task.objects.all()
    return render(request, 'core/task_list.html', {'tasks': tasks})


@login_required
def leaderboard(request):
    profiles = Profile.objects.order_by('-rating')[:100]
    return render(request, 'core/leaderboard.html', {'profiles': profiles})


# PvP Логика
@login_required
def pvp_lobby(request):
    open_match = Match.objects.filter(player2__isnull=True, is_active=True).exclude(player1=request.user).first()
    if open_match:
        open_match.player2 = request.user
        open_match.task = Task.objects.order_by('?').first()
        open_match.save()
        return redirect('solve_pvp', match_id=open_match.id)
    match = Match.objects.filter(player1=request.user, player2__isnull=True, is_active=True).first()
    if not match:
        match = Match.objects.create(player1=request.user)
    return render(request, 'core/pvp_waiting.html', {'match': match})


@login_required
def solve_pvp(request, match_id):
    match = get_object_or_404(Match, id=match_id)
    if not match.is_active:
        return render(request, 'core/pvp_result.html', {'match': match})
    if request.method == 'POST':
        if request.POST.get('answer', '').strip().lower() == match.task.answer.lower():
            match.winner = request.user
            match.is_active = False
            match.save()
            request.user.profile.rating += 50
            request.user.profile.save()
            return redirect('solve_pvp', match_id=match.id)
    return render(request, 'core/solve_pvp.html', {'match': match, 'task': match.task})


@login_required
def check_match_status(request, match_id):
    match = get_object_or_404(Match, id=match_id)
    return JsonResponse({'ready': match.player2 is not None, 'active': match.is_active})


def logout_view(request):
    auth_logout(request)
    return redirect('index')


def register(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            auth_login(request, user)
            return redirect('index')
    else:
        form = UserCreationForm()
    return render(request, 'registration/register.html', {'form': form})


@login_required
def generate_variant(request):
    all_tasks = list(Task.objects.all())
    count = min(len(all_tasks), 5)
    variant_tasks = random.sample(all_tasks, count) if all_tasks else []
    return render(request, 'core/variant.html', {'tasks': variant_tasks})