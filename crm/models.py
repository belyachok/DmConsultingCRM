from django.db import models
from django.contrib.auth.models import AbstractUser
from django.urls import reverse
from decimal import Decimal

class Employee(AbstractUser):
    middle_name = models.CharField('Отчество', max_length=50, blank=True)
    position = models.CharField('Должность', max_length=100, blank=True)
    phone = models.CharField('Телефон', max_length=20, blank=True)
    hire_date = models.DateField('Дата приёма', null=True, blank=True)

    ROLE_CHOICES = (
        ('manager', 'Менеджер по продажам'),
        ('head', 'Руководитель отдела'),
        ('director', 'Коммерческий директор'),
        ('admin', 'Администратор'),
    )
    role = models.CharField('Роль', max_length=20, choices=ROLE_CHOICES, default='manager')
    is_active = models.BooleanField('Активен', default=True)

    # Исправляем конфликт обратных ссылок
    groups = models.ManyToManyField(
        'auth.Group',
        related_name='employee_groups',
        blank=True,
        verbose_name='groups',
        help_text='The groups this user belongs to.',
    )
    user_permissions = models.ManyToManyField(
        'auth.Permission',
        related_name='employee_permissions',
        blank=True,
        verbose_name='user permissions',
        help_text='Specific permissions for this user.',
    )

    class Meta:
        verbose_name = 'Сотрудник'
        verbose_name_plural = 'Сотрудники'

    def __str__(self):
        return f'{self.last_name} {self.first_name} {self.middle_name}'

class Client(models.Model):
    STATUS_CHOICES = (
        ('potential', 'Потенциальный'),
        ('active', 'Активный'),
        ('inactive', 'Неактивный'),
    )
    full_name = models.CharField('Полное наименование', max_length=200)
    short_name = models.CharField('Сокращённое наименование', max_length=100, blank=True)
    inn = models.CharField('ИНН', max_length=12, blank=True)
    kpp = models.CharField('КПП', max_length=9, blank=True)
    ogrn = models.CharField('ОГРН', max_length=13, blank=True)
    legal_address = models.CharField('Юридический адрес', max_length=250, blank=True)
    actual_address = models.CharField('Фактический адрес', max_length=250, blank=True)
    phone = models.CharField('Телефон', max_length=20, blank=True)
    email = models.EmailField('Email', blank=True)
    status = models.CharField('Статус', max_length=20, choices=STATUS_CHOICES, default='potential')
    responsible_employee = models.ForeignKey(
        Employee, on_delete=models.SET_NULL, null=True, blank=True,
        verbose_name='Ответственный менеджер', related_name='clients'
    )
    first_contact_date = models.DateField('Дата первого обращения', null=True, blank=True)
    last_contact_date = models.DateField('Дата последнего контакта', null=True, blank=True)
    created_at = models.DateTimeField('Дата создания', auto_now_add=True)
    updated_at = models.DateTimeField('Дата обновления', auto_now=True)

    class Meta:
        verbose_name = 'Клиент'
        verbose_name_plural = 'Клиенты'

    def __str__(self):
        return self.full_name

class ContactPerson(models.Model):
    client = models.ForeignKey(Client, on_delete=models.CASCADE, verbose_name='Клиент', related_name='contacts')
    last_name = models.CharField('Фамилия', max_length=50)
    first_name = models.CharField('Имя', max_length=50)
    middle_name = models.CharField('Отчество', max_length=50, blank=True)
    position = models.CharField('Должность', max_length=100, blank=True)
    phone = models.CharField('Телефон', max_length=20, blank=True)
    email = models.EmailField('Email', blank=True)
    is_main = models.BooleanField('Основное контактное лицо', default=False)

    class Meta:
        verbose_name = 'Контактное лицо'
        verbose_name_plural = 'Контактные лица'

    def __str__(self):
        return f'{self.last_name} {self.first_name} ({self.client.short_name})'

class DealStatus(models.Model):
    name = models.CharField('Наименование', max_length=50)
    sort_order = models.PositiveSmallIntegerField('Порядок сортировки', default=0)
    color = models.CharField('Цвет (HEX)', max_length=7, default='#CCCCCC')
    weight = models.DecimalField('Вес для прогноза', max_digits=3, decimal_places=2, default=0.0)

    class Meta:
        verbose_name = 'Статус сделки'
        verbose_name_plural = 'Статусы сделок'
        ordering = ['sort_order']

    def __str__(self):
        return self.name

class LeadSource(models.Model):
    name = models.CharField('Наименование', max_length=50)
    description = models.CharField('Описание', max_length=200, blank=True)

    class Meta:
        verbose_name = 'Источник лида'
        verbose_name_plural = 'Источники лидов'

    def __str__(self):
        return self.name

class Service(models.Model):
    code = models.CharField('Код', max_length=20, unique=True)
    name = models.CharField('Наименование', max_length=150)
    base_price = models.DecimalField('Базовая цена', max_digits=12, decimal_places=2, default=0)
    unit = models.CharField('Единица измерения', max_length=20, blank=True)
    typical_days = models.PositiveSmallIntegerField('Типовой срок (дней)', default=1)
    description = models.TextField('Описание', blank=True)
    is_active = models.BooleanField('Активна', default=True)

    class Meta:
        verbose_name = 'Услуга'
        verbose_name_plural = 'Услуги'

    def __str__(self):
        return f'{self.code} - {self.name}'

class Deal(models.Model):
    client = models.ForeignKey(Client, on_delete=models.CASCADE, verbose_name='Клиент', related_name='deals')
    responsible_employee = models.ForeignKey(
        Employee, on_delete=models.SET_NULL, null=True, verbose_name='Ответственный менеджер', related_name='deals'
    )
    name = models.CharField('Название сделки', max_length=200, blank=True)
    status = models.ForeignKey(DealStatus, on_delete=models.PROTECT, verbose_name='Статус')
    source = models.ForeignKey(LeadSource, on_delete=models.SET_NULL, null=True, blank=True, verbose_name='Источник')
    description = models.TextField('Описание потребностей', blank=True)
    created_at = models.DateTimeField('Дата создания', auto_now_add=True)
    updated_at = models.DateTimeField('Дата обновления', auto_now=True)
    closed_at = models.DateTimeField('Дата закрытия', null=True, blank=True)
    closed_reason = models.CharField('Причина закрытия', max_length=100, blank=True)

    class Meta:
        verbose_name = 'Сделка'
        verbose_name_plural = 'Сделки'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.name or self.client.short_name} - {self.status.name}'

    def total_amount(self):
        from django.db.models import Sum, F
        total = self.deal_services.aggregate(
            total=Sum(F('quantity') * F('unit_price'))
        )['total'] or Decimal('0')
        return total

class DealService(models.Model):
    deal = models.ForeignKey(Deal, on_delete=models.CASCADE, verbose_name='Сделка', related_name='deal_services')
    service = models.ForeignKey(Service, on_delete=models.PROTECT, verbose_name='Услуга')
    quantity = models.DecimalField('Количество', max_digits=10, decimal_places=2, default=1)
    unit_price = models.DecimalField('Цена за единицу', max_digits=12, decimal_places=2)

    class Meta:
        verbose_name = 'Услуга в сделке'
        verbose_name_plural = 'Услуги в сделках'
        unique_together = ('deal', 'service')

    def __str__(self):
        return f'{self.deal} - {self.service.name}'

class CommercialOffer(models.Model):
    deal = models.ForeignKey(Deal, on_delete=models.CASCADE, verbose_name='Сделка', related_name='offers')
    version = models.PositiveSmallIntegerField('Версия', default=1)
    file_path = models.FileField('Файл PDF', upload_to='offers/%Y/%m/%d/', blank=True)
    created_at = models.DateTimeField('Дата создания', auto_now_add=True)
    created_by = models.ForeignKey(Employee, on_delete=models.SET_NULL, null=True, verbose_name='Кто создал')
    sent_at = models.DateTimeField('Дата отправки клиенту', null=True, blank=True)

    class Meta:
        verbose_name = 'Коммерческое предложение'
        verbose_name_plural = 'Коммерческие предложения'
        unique_together = ('deal', 'version')
        ordering = ['-created_at']

    def __str__(self):
        return f'КП №{self.id} (версия {self.version}) по сделке {self.deal.id}'

class Contract(models.Model):
    deal = models.OneToOneField(Deal, on_delete=models.CASCADE, verbose_name='Сделка', related_name='contract')
    number = models.CharField('Номер договора', max_length=50, blank=True)
    signed_at = models.DateField('Дата подписания', null=True, blank=True)
    file_path = models.FileField('Файл договора', upload_to='contracts/%Y/%m/%d/', blank=True)

    class Meta:
        verbose_name = 'Договор'
        verbose_name_plural = 'Договоры'

    def __str__(self):
        return f'Договор №{self.number} по сделке {self.deal.id}'

class Task(models.Model):
    deal = models.ForeignKey(Deal, on_delete=models.CASCADE, verbose_name='Сделка', null=True, blank=True, related_name='tasks')
    author = models.ForeignKey(Employee, on_delete=models.SET_NULL, null=True, verbose_name='Автор', related_name='created_tasks')
    assignee = models.ForeignKey(Employee, on_delete=models.CASCADE, verbose_name='Исполнитель', related_name='assigned_tasks')
    title = models.CharField('Заголовок', max_length=200)
    description = models.TextField('Описание', blank=True)
    due_date = models.DateTimeField('Срок выполнения')
    is_completed = models.BooleanField('Выполнена', default=False)
    completed_at = models.DateTimeField('Дата выполнения', null=True, blank=True)
    created_at = models.DateTimeField('Дата создания', auto_now_add=True)

    class Meta:
        verbose_name = 'Задача'
        verbose_name_plural = 'Задачи'
        ordering = ['due_date']

    def __str__(self):
        return f'{self.title} -> {self.assignee}'