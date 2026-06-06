from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.db.models import Sum, F
from django.utils import timezone
from decimal import Decimal
import json

from .models import Deal, DealStatus, Client, Task, CommercialOffer, Employee
from .forms import DealForm, ClientForm, TaskForm
from .services import sync_with_1c
from .utils import generate_pdf_from_html

@login_required
def dashboard(request):
    user = request.user
    if user.role == 'manager':
        deals = Deal.objects.filter(responsible_employee=user)
    else:
        deals = Deal.objects.all()

    total_open = deals.exclude(status__name__in=['Договор подписан', 'Отказ']).aggregate(
        total=Sum(F('deal_services__quantity') * F('deal_services__unit_price'))
    )['total'] or Decimal('0')

    context = {
        'new_deals_today': deals.filter(created_at__date=timezone.now().date()).count(),
        'overdue_tasks': Task.objects.filter(assignee=user, is_completed=False, due_date__lt=timezone.now()).count(),
        'open_deals_total': total_open,
        'recent_deals': deals.order_by('-created_at')[:10],
    }
    return render(request, 'crm/dashboard.html', context)

@login_required
def deal_list(request):
    deals = Deal.objects.select_related('client', 'responsible_employee', 'status')
    if request.user.role == 'manager':
        deals = deals.filter(responsible_employee=request.user)
    status_id = request.GET.get('status')
    if status_id:
        deals = deals.filter(status_id=status_id)
    manager_id = request.GET.get('manager')
    if manager_id and request.user.role in ['head', 'director', 'admin']:
        deals = deals.filter(responsible_employee_id=manager_id)
    context = {
        'deals': deals,
        'statuses': DealStatus.objects.all(),
        'managers': Employee.objects.filter(role='manager', is_active=True),
    }
    return render(request, 'crm/deal_list.html', context)

@login_required
def deal_detail(request, pk):
    deal = get_object_or_404(Deal, pk=pk)
    if request.user.role == 'manager' and deal.responsible_employee != request.user:
        return render(request, '403.html', status=403)
    context = {
        'deal': deal,
        'tasks': deal.tasks.all(),
        'offers': deal.offers.all(),
        'contract': getattr(deal, 'contract', None),
    }
    return render(request, 'crm/deal_detail.html', context)

@login_required
def deal_create(request):
    if request.method == 'POST':
        form = DealForm(request.POST)
        if form.is_valid():
            deal = form.save(commit=False)
            if not deal.responsible_employee:
                deal.responsible_employee = request.user
            deal.save()
            return redirect('deal_detail', pk=deal.pk)
    else:
        form = DealForm()
    return render(request, 'crm/deal_form.html', {'form': form, 'title': 'Новая сделка'})

@login_required
def deal_edit(request, pk):
    deal = get_object_or_404(Deal, pk=pk)
    if request.user.role == 'manager' and deal.responsible_employee != request.user:
        return render(request, '403.html', status=403)
    if request.method == 'POST':
        form = DealForm(request.POST, instance=deal)
        if form.is_valid():
            form.save()
            return redirect('deal_detail', pk=deal.pk)
    else:
        form = DealForm(instance=deal)
    return render(request, 'crm/deal_form.html', {'form': form, 'title': 'Редактирование сделки'})

@login_required
def change_deal_status(request, pk):
    if request.method != 'POST':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    deal = get_object_or_404(Deal, pk=pk)
    if request.user.role == 'manager' and deal.responsible_employee != request.user:
        return JsonResponse({'error': 'Permission denied'}, status=403)
    data = json.loads(request.body)
    new_status_id = data.get('status_id')
    new_status = get_object_or_404(DealStatus, pk=new_status_id)
    allowed = {1: [2], 2: [3,7], 3: [4,7], 4: [5,7], 5: [6,7], 6: [], 7: []}
    if new_status_id not in allowed.get(deal.status_id, []):
        return JsonResponse({'error': 'Invalid status transition'}, status=400)
    old_status = deal.status
    deal.status = new_status
    if new_status.name == 'Договор подписан':
        deal.closed_at = timezone.now()
        sync_with_1c(deal.id)
    deal.save()
    if new_status.name == 'КП отправлено' and old_status.name != 'КП отправлено':
        Task.objects.create(
            deal=deal,
            author=request.user,
            assignee=deal.responsible_employee,
            title='Подготовить коммерческое предложение',
            due_date=timezone.now() + timezone.timedelta(days=1)
        )
    return JsonResponse({'status': 'ok', 'new_status_name': new_status.name})

@login_required
def client_list(request):
    clients = Client.objects.select_related('responsible_employee')
    if request.user.role == 'manager':
        clients = clients.filter(responsible_employee=request.user)
    return render(request, 'crm/client_list.html', {'clients': clients})

@login_required
def client_create(request):
    if request.method == 'POST':
        form = ClientForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('client_list')
        else:
            # Если форма не валидна, вернём её с ошибками
            return render(request, 'crm/client_form.html', {'form': form, 'title': 'Новый клиент'})
    else:
        form = ClientForm()
    return render(request, 'crm/client_form.html', {'form': form, 'title': 'Новый клиент'})

@login_required
def client_edit(request, pk):
    client = get_object_or_404(Client, pk=pk)
    if request.method == 'POST':
        form = ClientForm(request.POST, instance=client)
        if form.is_valid():
            form.save()
            return redirect('client_list')
        else:
            return render(request, 'crm/client_form.html', {'form': form, 'title': 'Редактирование клиента'})
    else:
        form = ClientForm(instance=client)
    return render(request, 'crm/client_form.html', {'form': form, 'title': 'Редактирование клиента'})

@login_required
def task_create(request, deal_id=None):
    if deal_id:
        deal = get_object_or_404(Deal, pk=deal_id)
        initial = {'deal': deal}
    else:
        deal = None
        initial = {}
    if request.method == 'POST':
        form = TaskForm(request.POST)
        if form.is_valid():
            task = form.save(commit=False)
            if deal:
                task.deal = deal
            task.author = request.user
            task.save()
            return redirect('deal_detail' if deal else 'deal_list')
    else:
        form = TaskForm(initial=initial)
    return render(request, 'crm/task_form.html', {'form': form, 'deal': deal})

@login_required
def generate_commercial_offer(request, deal_id):
    deal = get_object_or_404(Deal, pk=deal_id)
    if request.user.role == 'manager' and deal.responsible_employee != request.user:
        return render(request, '403.html', status=403)
    if request.method == 'POST':
        from django.template.loader import render_to_string
        html_content = render_to_string('crm/offer_template.html', {'deal': deal})
        pdf_file = generate_pdf_from_html(html_content, f'offer_deal_{deal.id}.pdf')
        if pdf_file:
            version = deal.offers.count() + 1
            CommercialOffer.objects.create(
                deal=deal,
                version=version,
                file_path=pdf_file,
                created_by=request.user,
            )
        kp_status = DealStatus.objects.filter(name='КП отправлено').first()
        if kp_status and deal.status.name not in ['КП отправлено', 'Переговоры', 'Согласование договора']:
            deal.status = kp_status
            deal.save()
        return redirect('deal_detail', pk=deal.id)
    return render(request, 'crm/generate_offer.html', {'deal': deal})

@login_required
def report_funnel(request):
    if request.user.role == 'manager':
        deals = Deal.objects.filter(responsible_employee=request.user)
    else:
        deals = Deal.objects.all()
    
    statuses = DealStatus.objects.all().order_by('sort_order')
    managers = Employee.objects.filter(role='manager', is_active=True)
    
    table_data = []
    for manager in managers:
        row = {'manager': str(manager), 'statuses': []}
        for status in statuses:
            count = deals.filter(responsible_employee=manager, status=status).count()
            amount = deals.filter(responsible_employee=manager, status=status).aggregate(
                total=Sum(F('deal_services__quantity') * F('deal_services__unit_price'))
            )['total'] or Decimal('0')
            row['statuses'].append({
                'name': status.name,
                'count': count,
                'amount': amount,
                'color': status.color,
            })
        table_data.append(row)
    
    return render(request, 'crm/report_funnel.html', {
        'table_data': table_data,
        'statuses': statuses,
    })