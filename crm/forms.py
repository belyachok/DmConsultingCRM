from django import forms
from .models import Client, Deal, Task

class ClientForm(forms.ModelForm):
    class Meta:
        model = Client
        fields = ['full_name', 'short_name', 'inn', 'kpp', 'legal_address', 'actual_address', 'phone', 'email', 'responsible_employee']
        widgets = {
            'legal_address': forms.Textarea(attrs={'rows': 2}),
            'actual_address': forms.Textarea(attrs={'rows': 2}),
        }
        labels = {
            'full_name': 'Полное наименование',
            'short_name': 'Сокращённое наименование',
            'inn': 'ИНН',
            'kpp': 'КПП',
            'legal_address': 'Юридический адрес',
            'actual_address': 'Фактический адрес',
            'phone': 'Телефон',
            'email': 'Email',
            'responsible_employee': 'Ответственный менеджер',
        }

class DealForm(forms.ModelForm):
    class Meta:
        model = Deal
        fields = ['name', 'client', 'responsible_employee', 'status', 'source', 'description']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 3}),
        }

class TaskForm(forms.ModelForm):
    class Meta:
        model = Task
        fields = ['title', 'description', 'due_date', 'assignee']
        widgets = {
            'due_date': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
            'description': forms.Textarea(attrs={'rows': 2}),
        }