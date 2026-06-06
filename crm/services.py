import logging
import requests
from django.conf import settings
from decimal import Decimal

logger = logging.getLogger(__name__)

def calculate_funnel_forecast(deal_queryset):
    total_forecast = Decimal('0')
    by_status = {}
    for deal in deal_queryset:
        weight = deal.status.weight if deal.status.weight else Decimal('0')
        amount = deal.total_amount()
        forecast = amount * weight
        total_forecast += forecast
        by_status[deal.status.name] = by_status.get(deal.status.name, Decimal('0')) + forecast
    return {'total_forecast': total_forecast, 'by_status': by_status}

def sync_with_1c(deal_id):
    try:
        from .models import Deal
        deal = Deal.objects.select_related('client').get(pk=deal_id)
        contract = deal.contract
        if not contract:
            return {'status': 'error', 'message': 'Contract not found'}
        # Здесь должен быть реальный API вызов
        # response = requests.post(settings.ONEC_API_URL, json=payload, timeout=10)
        logger.info(f'[1C] Syncing deal {deal_id}')
        return {'status': 'ok'}
    except Exception as e:
        logger.error(f'1C sync failed for deal {deal_id}: {str(e)}')
        return {'status': 'error', 'message': str(e)}