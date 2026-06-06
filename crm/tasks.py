# Для Celery или фоновых задач (опционально)
# Сейчас просто заглушка
def sync_with_1c_task(deal_id):
    from .services import sync_with_1c
    return sync_with_1c(deal_id)