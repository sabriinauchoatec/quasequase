from django.db import migrations


def set_course_videos(apps, schema_editor):
    Curso = apps.get_model('academy', 'Curso')
    # Engenharia de Software -> vídeo indicado pelo usuário
    Curso.objects.filter(nome='Software').update(video_url='https://youtu.be/grcIjJ6bx8k?list=PLpdAy0tYrnKznoeLzn06M-izJJpoEyzHC')
    # Mecânica -> vídeo indicado pelo usuário
    Curso.objects.filter(nome='Mecanica').update(video_url='https://youtu.be/jQI0bsCtdws?list=PLEfwqyY2ox86LhxKybOY3_IG-7R5herLC')


def unset_course_videos(apps, schema_editor):
    Curso = apps.get_model('academy', 'Curso')
    Curso.objects.filter(nome='Software', video_url='https://youtu.be/grcIjJ6bx8k?list=PLpdAy0tYrnKznoeLzn06M-izJJpoEyzHC').update(video_url=None)
    Curso.objects.filter(nome='Mecanica', video_url='https://youtu.be/jQI0bsCtdws?list=PLEfwqyY2ox86LhxKybOY3_IG-7R5herLC').update(video_url=None)


class Migration(migrations.Migration):
    dependencies = [
        ('academy', '0003_vocationaltestresult'),
    ]

    operations = [
        migrations.RunPython(set_course_videos, unset_course_videos),
    ]
