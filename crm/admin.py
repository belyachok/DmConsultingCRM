from django.contrib import admin
from .models import (
    Employee, Client, ContactPerson, DealStatus, LeadSource,
    Service, Deal, DealService, CommercialOffer, Contract, Task
)

admin.site.register(Employee)
admin.site.register(Client)
admin.site.register(ContactPerson)
admin.site.register(DealStatus)
admin.site.register(LeadSource)
admin.site.register(Service)
admin.site.register(Deal)
admin.site.register(DealService)
admin.site.register(CommercialOffer)
admin.site.register(Contract)
admin.site.register(Task)