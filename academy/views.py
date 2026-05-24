import json

from urllib.parse import parse_qs, urlencode, urlparse

from django.contrib import messages
from django.contrib.auth import login as auth_login, logout as auth_logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.http import Http404, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.csrf import ensure_csrf_cookie
from django.views.decorators.http import require_POST

from .models import Curso, VocationalTestResult

@ensure_csrf_cookie
def index(request):
    # Busca todos os cursos do banco de dados
    lista_cursos = Curso.objects.all()
    
    # Passa a lista para o dicionário de contexto
    return render(request, 'academy/index.html', {'cursos': lista_cursos})


def get_video_embed_info(video_url):
    if not video_url:
        return None
    parsed = urlparse(video_url)
    video_id = None
    if parsed.hostname and 'youtu.be' in parsed.hostname:
        video_id = parsed.path.lstrip('/')
    elif parsed.hostname and 'youtube.com' in parsed.hostname:
        if parsed.path.startswith('/embed/'):
            video_id = parsed.path.split('/embed/')[-1]
        else:
            video_id = parse_qs(parsed.query).get('v', [None])[0]
    if not video_id:
        return None
    params = {
        'rel': 0,
        'modestbranding': 1,
        'playsinline': 1,
    }
    query = parse_qs(parsed.query)
    if 'list' in query:
        params['list'] = query['list'][0]
    embed_url = f'https://www.youtube.com/embed/{video_id}?{urlencode(params)}'
    watch_url = f'https://www.youtube.com/watch?v={video_id}'
    if 'list' in params:
        watch_url += f"&list={params['list']}"
    return {'embed_url': embed_url, 'watch_url': watch_url}


@login_required(login_url='login')
def curso_detail(request, curso_id):
    curso = get_object_or_404(Curso, pk=curso_id)
    video_info = get_video_embed_info(curso.video_url)
    return render(request, 'academy/curso_detail.html', {'curso': curso, 'video_info': video_info})

@login_required(login_url='login')
def enroll_course(request, curso_id):
    curso = get_object_or_404(Curso, pk=curso_id)
    messages.success(request, f'Você foi inscrito no curso {curso.get_nome_display()} com sucesso!')
    return redirect('curso_detail', curso_id=curso.id)

@login_required(login_url='login')
def comece_agora(request):
    return redirect('index')

def login_view(request):
    if request.user.is_authenticated:
        return redirect('index')

    next_value = request.POST.get('next') or request.GET.get('next', '')
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            auth_login(request, user)
            remember_me = request.POST.get('remember_me') == 'on'
            if remember_me:
                request.session.set_expiry(1209600)
            else:
                request.session.set_expiry(0)
            next_url = request.POST.get('next') or request.GET.get('next') or 'index'
            return redirect(next_url)
    else:
        form = AuthenticationForm()

    return render(request, 'academy/login.html', {'form': form, 'next': next_value})


def register(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            auth_login(request, user)
            return redirect('index')
    else:
        form = UserCreationForm()
    return render(request, 'academy/register.html', {'form': form})

def logout_view(request):
    auth_logout(request)
    return redirect('index')

@login_required(login_url='login')
@require_POST
def save_vocational_result(request):
    try:
        data = json.loads(request.body.decode('utf-8'))
    except json.JSONDecodeError:
        return JsonResponse({'error': 'Payload inválido'}, status=400)

    result = data.get('result')
    title = data.get('title', '')
    description = data.get('description', '')
    scores = data.get('scores', {})

    if not result:
        return JsonResponse({'error': 'Resultado inválido'}, status=400)

    VocationalTestResult.objects.update_or_create(
        user=request.user,
        defaults={
            'result': result,
            'title': title,
            'description': description,
            'score_data': scores,
        }
    )

    return JsonResponse({'saved': True, 'result': result, 'title': title})


def all_courses(request):
    return render(request, 'academy/all-courses.html')

def ranking(request):
    return render(request, 'academy/ranking.html')

def professors(request):
    return render(request, 'academy/professors.html')

def calculator(request):
    return render(request, 'academy/calculator.html')

def timer(request):
    return render(request, 'academy/timer.html')

def news(request):
    return render(request, 'academy/news.html')

def lessons(request):
    return render(request, 'academy/lessons.html')

def lesson_module(request, module_slug):
    lesson_modules = {
        'programacao-python': {
            'title': 'Programação em Python',
            'area': 'Software',
            'description': 'Aprenda lógica, estruturas e boas práticas em Python com módulos práticos.',
            'level': 'Iniciante',
            'xp': 125,
            'professor': 'Prof. Lucas Almeida',
            'duration': '38 min',
            'video_url': 'https://www.youtube.com/watch?v=rfscVS0vtbw',
            'notes': 'Use o cronômetro para medir o tempo de estudo e acompanhar seu progresso.',
            'lessons': [
                'Introdução ao Python',
                'Estruturas de Controle e Funções',
                'Bibliotecas e Boas Práticas'
            ]
        },
        'mecanica-dos-solidos': {
            'title': 'Mecânica dos Sólidos',
            'area': 'Mecânica',
            'description': 'Estude tensões, deformações e análise de materiais em uma aula prática.',
            'level': 'Intermediário',
            'xp': 145,
            'professor': 'Profa. Mariana Silva',
            'duration': '42 min',
            'video_url': 'https://youtu.be/jQI0bsCtdws?list=PLEfwqyY2ox86LhxKybOY3_IG-7R5herLC',
            'notes': 'Reveja os exemplos de cálculo enquanto acompanha o vídeo.',
            'lessons': [
                'Introdução ao Cálculo 1',
                'Análise de Tensões',
                'Deformações em Materiais'
            ]
        },
        'circuitos-eletricos': {
            'title': 'Circuitos Elétricos',
            'area': 'Elétrica',
            'description': 'Domine corrente, tensão e componentes em circuitos essenciais.',
            'level': 'Intermediário',
            'xp': 135,
            'professor': 'Prof. Rafael Costa',
            'duration': '45 min',
            'video_url': 'https://www.youtube.com/watch?v=Qe9FdF6Obhs',
            'notes': 'Faça anotações durante a aula para otimizar a revisão.',
            'lessons': [
                'Lei de Ohm e Resistores',
                'Circuitos Série e Paralelo',
                'Análise Nodal e Malha'
            ]
        },
        'projetos-de-infraestrutura': {
            'title': 'Projetos de Infraestrutura',
            'area': 'Civil',
            'description': 'Aprenda a planejar e executar projetos urbanos com foco em engenharia civil.',
            'level': 'Avançado',
            'xp': 160,
            'professor': 'Profa. Ana Pereira',
            'duration': '50 min',
            'video_url': 'https://www.youtube.com/watch?v=Gv5MwjxOTlk',
            'notes': 'Revise os requisitos de projeto e aplique no cronômetro de estudo.',
            'lessons': [
                'Planejamento de Obras',
                'Gerenciamento de Projetos',
                'Sustentabilidade em Infraestrutura'
            ]
        },
        'processos-quimicos': {
            'title': 'Processos Químicos',
            'area': 'Química',
            'description': 'Entenda reações, separações e controle em processos industriais.',
            'level': 'Avançado',
            'xp': 150,
            'professor': 'Prof. Vinicius Ramos',
            'duration': '48 min',
            'video_url': 'https://www.youtube.com/watch?v=zeFEMUyj6To',
            'notes': 'Assista e registre os principais pontos para simulações de processos.',
            'lessons': [
                'Termodinâmica Aplicada',
                'Reatores e Separações',
                'Balanceamento de Massa e Energia'
            ]
        },
        'sustentabilidade': {
            'title': 'Sustentabilidade',
            'area': 'Ambiental',
            'description': 'Explore recursos hídricos, tratamento de resíduos e avaliação ambiental.',
            'level': 'Intermediário',
            'xp': 130,
            'professor': 'Profa. Bianca Ferreira',
            'duration': '40 min',
            'video_url': 'https://www.youtube.com/watch?v=w3LhGa1t7JU',
            'notes': 'Use o cronômetro para acompanhar a duração de cada bloco de estudo.',
            'lessons': [
                'Ciclo da Água',
                'Gestão de Resíduos',
                'Avaliação de Impacto Ambiental'
            ]
        },
        'arquitetura-de-dados': {
            'title': 'Arquitetura de Dados',
            'area': 'Dados',
            'description': 'Aprenda a criar pipelines e armazenar dados com qualidade e segurança.',
            'level': 'Intermediário',
            'xp': 140,
            'professor': 'Prof. André Souza',
            'duration': '46 min',
            'video_url': 'https://www.youtube.com/watch?v=1c8eRkyWLMo',
            'notes': 'Mantenha o foco para entender como os dados fluem nos sistemas.',
            'lessons': [
                'Modelagem de Dados',
                'ETL e Armazenamento',
                'Governança de Dados'
            ]
        },
        'automacao-industrial': {
            'title': 'Automação Industrial',
            'area': 'Automação',
            'description': 'Conheça CLPs, sensores e sistemas de controle para processos automatizados.',
            'level': 'Intermediário',
            'xp': 138,
            'professor': 'Profa. Marina Costa',
            'duration': '44 min',
            'video_url': 'https://www.youtube.com/watch?v=2YedSME8XWg',
            'notes': 'Aperfeiçoe seu aprendizado com exemplos reais de automação.',
            'lessons': [
                'CLPs e Sensores',
                'Sistemas SCADA',
                'Lógica de Controle'
            ]
        },
        'redes-digitais': {
            'title': 'Redes Digitais',
            'area': 'Computação',
            'description': 'Domine protocolos, roteadores e segurança em comunicação digital.',
            'level': 'Intermediário',
            'xp': 150,
            'professor': 'Prof. Beatriz Kim',
            'duration': '50 min',
            'video_url': 'https://www.youtube.com/watch?v=3QhU9jd03a0',
            'notes': 'Reserve tempo para praticar os conceitos após assistir ao vídeo.',
            'lessons': [
                'Lógica Digital',
                'Protocolos e Camadas',
                'Segurança de Redes'
            ]
        },
        'gestao-de-operacoes': {
            'title': 'Gestão de Operações',
            'area': 'Logística',
            'description': 'Planeje cadeias de suprimentos e processos para operações mais eficientes.',
            'level': 'Iniciante',
            'xp': 120,
            'professor': 'Prof. Marcelo Lima',
            'duration': '39 min',
            'video_url': 'https://www.youtube.com/watch?v=uQX8Y9yEe6M',
            'notes': 'Aplique conceitos de fluxo de trabalho enquanto assiste ao vídeo.',
            'lessons': [
                'Cadeia de Suprimentos',
                'Planejamento de Produção',
                'Indicadores de Desempenho'
            ]
        },
        'engenharia-quimica': {
            'title': 'Engenharia Química',
            'area': 'Química',
            'description': 'Entenda fundamentos de reações, operações unitárias e processos químicos.',
            'level': 'Intermediário',
            'xp': 145,
            'professor': 'Profa. Carla Mendes',
            'duration': '50 min',
            'video_url': 'https://www.youtube.com/watch?v=jZxyD8I0aX8',
            'notes': 'Anote os principais métodos de separação usados na indústria química.',
            'lessons': [
                'Termodinâmica Aplicada',
                'Operações Unitárias',
                'Controle de Processos'
            ]
        },
        'engenharia-ambiental': {
            'title': 'Engenharia Ambiental',
            'area': 'Ambiental',
            'description': 'Explore recursos hídricos, avaliação de impacto e gestão ambiental.',
            'level': 'Intermediário',
            'xp': 135,
            'professor': 'Profa. Mariana Teixeira',
            'duration': '46 min',
            'video_url': 'https://www.youtube.com/watch?v=5L6JmAdvjAQ',
            'notes': 'Use o cronômetro para dividir o estudo em blocos com foco em sustentabilidade.',
            'lessons': [
                'Tratamento de Água',
                'Gestão de Resíduos',
                'Licenciamento Ambiental'
            ]
        },
        'analise-estrutural': {
            'title': 'Análise Estrutural',
            'area': 'Civil',
            'description': 'Estude estabilidade e comportamento estrutural de elementos de engenharia.',
            'level': 'Intermediário',
            'xp': 148,
            'professor': 'Prof. Eduardo Nunes',
            'duration': '47 min',
            'video_url': 'https://www.youtube.com/watch?v=8fCy5xxRk8c',
            'notes': 'Utilize o cronômetro para dividir seu estudo entre teoria e exemplos práticos.',
            'lessons': [
                'Introdução ao Cálculo 1',
                'Cargas em Vigas e Treliças',
                'Dimensionamento Estrutural'
            ]
        },
        'controle-de-processos': {
            'title': 'Controle de Processos',
            'area': 'Automação',
            'description': 'Conheça sistemas de controle, PID e automação industrial aplicada.',
            'level': 'Intermediário',
            'xp': 142,
            'professor': 'Profa. Renata Silva',
            'duration': '44 min',
            'video_url': 'https://www.youtube.com/watch?v=mxnzV4wDPOA',
            'notes': 'Pratique as ideias de malha de controle enquanto assiste ao vídeo.',
            'lessons': [
                'Malhas de Controle',
                'PID e Ajustes',
                'Instrumentação Industrial'
            ]
        },
        'energias-renovaveis': {
            'title': 'Energias Renováveis',
            'area': 'Energia',
            'description': 'Veja como energia solar, eólica e outras fontes são integradas à engenharia atual.',
            'level': 'Intermediário',
            'xp': 148,
            'professor': 'Prof. Lucas Moreira',
            'duration': '45 min',
            'video_url': 'https://www.youtube.com/watch?v=4zR6CjKqpaw',
            'notes': 'Reflita sobre aplicações sustentáveis e sistemas híbridos durante o estudo.',
            'lessons': [
                'Energia Solar e Eólica',
                'Sistemas Híbridos',
                'Armazenamento de Energia'
            ]
        },
        'inteligencia-artificial': {
            'title': 'Inteligência Artificial',
            'area': 'Computação',
            'description': 'Aprenda os conceitos essenciais de IA e suas aplicações em engenharia inteligente.',
            'level': 'Avançado',
            'xp': 155,
            'professor': 'Profa. Júlia Andrade',
            'duration': '52 min',
            'video_url': 'https://www.youtube.com/watch?v=e6egbGQjtzA',
            'notes': 'Use o cronômetro para manter foco enquanto você revisa conceitos complexos.',
            'lessons': [
                'Fundamentos de IA',
                'Aprendizado de Máquina',
                'IA em Projetos de Engenharia'
            ]
        },
    }

    lesson = lesson_modules.get(module_slug)
    if lesson is None:
        from django.http import Http404
        raise Http404('Módulo não encontrado')

    lesson_video_info = get_video_embed_info(lesson.get('video_url'))
    return render(request, 'academy/lesson_module.html', {'lesson': lesson, 'video_info': lesson_video_info})

@login_required(login_url='login')
def student_progress(request):
    test_result = getattr(request.user, 'vocational_test_result', None)
    return render(request, 'academy/student_progress.html', {'test_result': test_result})