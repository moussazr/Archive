import requests
import time
from bs4 import BeautifulSoup
from .config import ENROLL_URL, TIMEOUT, USER_AGENT

# إنشاء session مشترك للحفاظ على الكوكيز
session = requests.Session()
session.headers.update({
    'User-Agent': USER_AGENT,
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7',
    'Accept-Language': 'en-US,en;q=0.9',
    'Accept-Encoding': 'gzip, deflate, br',
    'Connection': 'keep-alive',
    'Upgrade-Insecure-Requests': '1',
    'Sec-Fetch-Site': 'same-origin',
    'Sec-Fetch-Mode': 'navigate',
    'Sec-Fetch-User': '?1',
    'Sec-Fetch-Dest': 'document',
    'Cache-Control': 'max-age=0',
})

def get_viewstate():
    """الحصول على ViewState من الصفحة"""
    try:
        r = session.get(ENROLL_URL, timeout=TIMEOUT)
        r.raise_for_status()
        soup = BeautifulSoup(r.text, "html.parser")
        # البحث عن ViewState في form enrollForm
        viewstate_input = soup.find("input", {"id": "javax.faces.ViewState"})
        if viewstate_input and "value" in viewstate_input.attrs:
            return viewstate_input["value"]
        return None
    except Exception as e:
        print(f"Error getting ViewState: {e}")
        return None

def send_request(phone, card, date, debug=False):
    """
    إرسال طلب التحقق إلى BaridiWeb
    
    Args:
        phone: رقم الهاتف (بدون مسافات، سيتم تنسيقه تلقائياً)
        card: رقم البطاقة (بدون مسافات، سيتم تنسيقه تلقائياً)
        date: تاريخ الانتهاء (MM/YY)
        debug: عرض معلومات تفصيلية
    
    Returns:
        tuple: (response_text, error_message, response_url)
    """
    try:
        # الحصول على ViewState جديد لكل طلب
        if debug:
            print("  Getting ViewState...")
        viewstate = get_viewstate()
        if not viewstate:
            return None, "Error: Could not get ViewState", None
        if debug:
            print(f"  ViewState obtained: {viewstate[:50]}...")
        
        # تنسيق الأرقام بإضافة المسافات
        from .utils import format_phone, format_card
        phone_formatted = format_phone(phone)
        card_formatted = format_card(card)
        
        if debug:
            print(f"  Formatted phone: {phone_formatted}")
            print(f"  Formatted card: {card_formatted}")
            print(f"  Date: {date}")
        
        # إعداد البيانات (حقول JSF)
        data = {
            "enrollForm": "enrollForm",
            "enrollForm:ext_phone": phone_formatted,
            "enrollForm:ext_cardNumber": card_formatted,
            "enrollForm:ext_cardExpiryDate": date,
            "enrollForm:submit": "",
            "javax.faces.ViewState": viewstate,
        }
        
        # إضافة Referer header
        headers = {
            'Referer': ENROLL_URL,
            'Origin': 'https://baridiweb.poste.dz',
            'Content-Type': 'application/x-www-form-urlencoded',
        }
        
        if debug:
            print(f"  Sending POST request to {ENROLL_URL}...")
        
        # إرسال الطلب مع retry mechanism
        max_retries = 3
        for attempt in range(max_retries):
            try:
                response = session.post(
                    ENROLL_URL,
                    data=data,
                    headers=headers,
                    timeout=TIMEOUT,
                    allow_redirects=True
                )
                break
            except requests.exceptions.Timeout:
                if attempt < max_retries - 1:
                    if debug:
                        print(f"  Timeout, retrying... ({attempt + 1}/{max_retries})")
                    time.sleep(1)
                    continue
                else:
                    raise
            except requests.exceptions.ConnectionError:
                if attempt < max_retries - 1:
                    if debug:
                        print(f"  Connection error, retrying... ({attempt + 1}/{max_retries})")
                    time.sleep(2)
                    continue
                else:
                    raise
        
        if debug:
            print(f"  Response status: {response.status_code}")
            print(f"  Response URL: {response.url}")
            print(f"  Response length: {len(response.text)} bytes")
        
        return response.text, None, response.url
        
    except requests.exceptions.RequestException as e:
        return None, f"Connection error: {str(e)}", None
    except Exception as e:
        return None, f"Unexpected error: {str(e)}", None
