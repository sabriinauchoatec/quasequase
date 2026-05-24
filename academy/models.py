from django.conf import settings
from django.db import models

class Curso(models.Model):
    TITULOS_CHOICES = [
        ('Civil', 'Engenharia Civil'),
        ('Software', 'Engenharia de Software'),
        ('Eletrica', 'Engenharia Elétrica'),
        ('Mecanica', 'Engenharia Mecânica'),
    ]
    
    nome = models.CharField(max_length=100, choices=TITULOS_CHOICES)
    descricao = models.TextField(max_length=255)
    quantidade_aulas = models.IntegerField(default=0)
    icone = models.CharField(max_length=50, help_text="Nome do ícone (ex: bi-code-slash)")
    video_url = models.URLField(blank=True, null=True, help_text="URL do vídeo do curso (YouTube, Vimeo, link direto MP4 etc.)")

    def __str__(self):
        return self.get_nome_display()


class VocationalTestResult(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='vocational_test_result')
    result = models.CharField(max_length=50)
    title = models.CharField(max_length=120, blank=True)
    description = models.TextField(blank=True)
    score_data = models.JSONField(blank=True, null=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.user.username}: {self.result}"