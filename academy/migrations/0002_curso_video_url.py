from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('academy', '0001_initial'),
    ]

    operations = [
        migrations.AddField(
            model_name='curso',
            name='video_url',
            field=models.URLField(blank=True, null=True, help_text='URL do vídeo do curso (YouTube, Vimeo, link direto MP4 etc.)'),
        ),
    ]
