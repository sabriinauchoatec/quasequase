from django.contrib import admin
from .models import Curso


@admin.register(Curso)
class CursoAdmin(admin.ModelAdmin):
    list_display = ('nome', 'quantidade_aulas', 'video_url')
    search_fields = ('nome', 'descricao', 'video_url')
