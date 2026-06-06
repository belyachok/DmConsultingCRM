from io import BytesIO
from django.core.files.base import ContentFile
from xhtml2pdf import pisa
import re

def generate_pdf_from_html(html_string, filename):
    """Генерация PDF из HTML (упрощённая версия)"""
    result = BytesIO()
    pdf = pisa.pisaDocument(BytesIO(html_string.encode('UTF-8')), result)
    if not pdf.err:
        return ContentFile(result.getvalue(), filename)
    return None

def validate_inn(inn):
    inn = str(inn).strip()
    if len(inn) not in (10, 12):
        return False
    if not inn.isdigit():
        return False
    if len(set(inn)) == 1:
        return False
    return True

def normalize_phone(phone):
    phone = re.sub(r'\D', '', phone)
    if phone.startswith('8') and len(phone) == 11:
        phone = '7' + phone[1:]
    if phone.startswith('7') and len(phone) == 11:
        return '+' + phone
    return phone

def get_client_ip(request):
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0]
    else:
        ip = request.META.get('REMOTE_ADDR')
    return ip