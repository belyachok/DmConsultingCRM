import logging
from django.utils import timezone
from .utils import get_client_ip

logger = logging.getLogger(__name__)

class LoggingMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        if request.user.is_authenticated and not request.path.startswith('/static/'):
            # Здесь можно сохранить лог в базу данных (модель LogEntry)
            logger.info(f'User {request.user} accessed {request.path}')
        return response