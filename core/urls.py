from django.urls import path
from . import views

urlpatterns = [
    path('', views.index_page, name='index'),
    path('tasks/', views.task_list, name='task_list'),
    path('tasks/solve/<int:task_id>/', views.solve_task, name='solve_task'),
    path('profile/', views.profile_view, name='profile'),
    path('profile/toggle/', views.toggle_timer, name='toggle_timer'),
    path('profile/update-timer/', views.update_timer_settings, name='update_timer_settings'),
    path('leaderboard/', views.leaderboard, name='leaderboard'),
    path('pvp/', views.pvp_lobby, name='pvp_lobby'),
    path('pvp/solve/<int:match_id>/', views.solve_pvp, name='solve_pvp'),
    path('pvp/check/<int:match_id>/', views.check_match_status, name='check_match_status'),
    path('generate-variant/', views.generate_variant, name='generate_variant'),
    path('register/', views.register, name='register'),
    path('logout/', views.logout_view, name='logout'),
]