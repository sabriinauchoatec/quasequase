from django.contrib import admin
from django.urls import path
from academy import views  # Verifique se essa linha exista
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', views.index, name='index'), # O segredo é essa linha aqui!
    path('curso/<int:curso_id>/', views.curso_detail, name='curso_detail'),
    path('curso/<int:curso_id>/inscrever/', views.enroll_course, name='enroll_course'),
    path('comece-agora/', views.comece_agora, name='comece_agora'),
    path('accounts/login/', views.login_view, name='login'),
    path('accounts/logout/', views.logout_view, name='logout'),
    path('accounts/register/', views.register, name='register'),
    path('vocacional/salvar/', views.save_vocational_result, name='save_vocational_result'),
    path('cursos/', views.all_courses, name='all_courses'),
    path('ranking/', views.ranking, name='ranking'),
    path('professores/', views.professors, name='professors'),
    path('calculadora/', views.calculator, name='calculator'),
    path('cronometro/', views.timer, name='timer'),
    path('noticias/', views.news, name='news'),
    path('aulas/', views.lessons, name='lessons'),
    path('aulas/modulo/<slug:module_slug>/', views.lesson_module, name='lesson_module'),
    path('progresso/', views.student_progress, name='student_progress'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
