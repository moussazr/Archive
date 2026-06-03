from bs4 import BeautifulSoup

def is_success(response_text: str, debug=False):
    """
    التحقق من نجاح الطلب بناءً على محتوى الاستجابة
    
    عند النجاح:
    - الحقول الأصلية (ext_phone, ext_cardNumber, ext_cardExpiryDate) غير موجودة
    - يوجد حقل OTP (int_otp) - Confirmation code
    - j_idt39 (رسائل الخطأ) فارغ
    
    عند الفشل:
    - الحقول الأصلية موجودة وتحتوي على القيم المدخلة
    - j_idt39 يحتوي على رسالة خطأ
    """
    if not response_text:
        if debug:
            print("  Response is empty")
        return False
    
    try:
        soup = BeautifulSoup(response_text, "html.parser")
        
        # البحث عن الحقول الأصلية
        phone_input = soup.find("input", {"id": "enrollForm:ext_phone"})
        card_input = soup.find("input", {"id": "enrollForm:ext_cardNumber"})
        expiry_input = soup.find("input", {"id": "enrollForm:ext_cardExpiryDate"})
        
        # البحث عن حقل OTP (علامة النجاح)
        otp_input = soup.find("input", {"id": "enrollForm:int_otp"})
        
        # التحقق من وجود form enrollForm
        enroll_form = soup.find("form", {"id": "enrollForm"})
        form_exists = enroll_form is not None
        
        # التحقق من وجود رسالة خطأ في j_idt39
        error_container = soup.find("div", {"id": "j_idt39"})
        has_error_message = False
        error_text = ""
        
        if error_container:
            # البحث عن رسائل الخطأ داخل الـ container
            error_messages = error_container.find_all("div", class_="ui-messages-error")
            if error_messages:
                has_error_message = True
                # استخراج نص الخطأ
                for msg in error_messages:
                    summary = msg.find("span", class_="ui-messages-error-summary")
                    if summary:
                        error_text = summary.get_text(strip=True)
                        break
        
        # التحقق من القيم في الحقول الأصلية (إن وجدت)
        phone_has_value = False
        card_has_value = False
        expiry_has_value = False
        
        if phone_input:
            phone_value = phone_input.get("value", "")
            phone_has_value = phone_value and phone_value.strip()
        
        if card_input:
            card_value = card_input.get("value", "")
            card_has_value = card_value and card_value.strip()
        
        if expiry_input:
            expiry_value = expiry_input.get("value", "")
            expiry_has_value = expiry_value and expiry_value.strip()
        
        if debug:
            print(f"  Debug Info:")
            print(f"     - Form 'enrollForm' exists: {form_exists}")
            print(f"     - Original fields exist:")
            print(f"       * Phone input: {phone_input is not None} (has value: {phone_has_value})")
            print(f"       * Card input: {card_input is not None} (has value: {card_has_value})")
            print(f"       * Expiry input: {expiry_input is not None} (has value: {expiry_has_value})")
            print(f"     - OTP field exists: {otp_input is not None}")
            print(f"     - Error container exists: {error_container is not None}")
            print(f"     - Has error message: {has_error_message}")
            if error_text:
                print(f"     - Error text: {error_text}")
        
        # إذا كان هناك رسالة خطأ = فشل
        if has_error_message:
            if debug:
                print(f"  FAILED: Error message found: {error_text}")
            return False
        
        # علامة النجاح: وجود حقل OTP وعدم وجود الحقول الأصلية
        if otp_input and not phone_input and not card_input and not expiry_input:
            if debug:
                print(f"  SUCCESS: OTP field found, original fields removed (data is correct!)")
            return True
        
        # إذا كانت الحقول الأصلية موجودة ومملوءة = فشل
        if phone_has_value or card_has_value or expiry_has_value:
            if debug:
                print(f"  FAILED: Original fields still contain values")
            return False
        
        # إذا كانت الحقول الأصلية موجودة لكن فارغة = حالة غريبة، نعتبرها فشل
        if phone_input or card_input or expiry_input:
            if debug:
                print(f"  FAILED: Original fields exist but empty (unusual state)")
            return False
        
        # إذا لم يكن هناك form = حالة غريبة
        if not form_exists:
            if debug:
                print(f"  WARNING: Form not found, but no clear success indicator")
            return False
        
        # أي حالة أخرى = فشل
        if debug:
            print(f"  FAILED: No clear success indicator")
        return False
        
    except Exception as e:
        if debug:
            print(f"  Exception in parsing: {e}")
            import traceback
            traceback.print_exc()
        # في حالة الخطأ في التحليل، نستخدم الطريقة القديمة
        response_text_lower = response_text.lower()
        
        # علامات الفشل الواضحة
        failure_indicators = [
            "ui-messages-error",
            "incorrect information entered",
            "incorrect information",
        ]
        
        # علامات النجاح
        success_indicators = [
            "confirmation code",
            "int_otp",
        ]
        
        has_failure = any(indicator in response_text_lower for indicator in failure_indicators)
        has_success = any(indicator in response_text_lower for indicator in success_indicators)
        
        if debug:
            print(f"  {'SUCCESS' if has_success and not has_failure else 'FAILED'} (fallback method)")
        return has_success and not has_failure
