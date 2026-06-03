# -*- coding: utf-8 -*-
"""
نظام الحماية المتقدم المرتبط بالجهاز
"""
import hashlib
import platform
import uuid
import os
import json
import base64
from datetime import datetime, timedelta
from cryptography.fernet import Fernet
from tkinter import Tk, Label, Entry, Button, messagebox, scrolledtext
import requests
import threading

# إعدادات الخادم (يمكن تعطيله)
SERVER_URL = "https://your-server.com/api/verify"  # ضع رابط الخادم هنا
USE_SERVER = False  # True للتفعيل، False للتعطيل

# مفتاح التشفير الرئيسي (يجب تغييره في الإنتاج)
MASTER_KEY = b'T9LISYA_MASTER_KEY_2024_SECURE_VERY_LONG_KEY_12345678'

def get_machine_id():
    """الحصول على Machine ID فريد للجهاز"""
    try:
        # MAC Address
        mac = ':'.join(['{:02x}'.format((uuid.getnode() >> elements) & 0xff) 
                       for elements in range(0, 2*6, 2)][::-1])
        
        # Computer Name
        computer_name = platform.node()
        
        # Username
        username = os.getenv('USERNAME') or os.getenv('USER') or 'Unknown'
        
        # Processor Info
        processor = platform.processor()
        
        # System Info
        system = platform.system()
        
        # دمج المعلومات وإنشاء Hash
        machine_string = f"{mac}|{computer_name}|{username}|{processor}|{system}"
        machine_id = hashlib.sha256(machine_string.encode()).hexdigest()[:32].upper()
        
        return machine_id
    except Exception as e:
        return "UNKNOWN_MACHINE_ID"

def generate_encryption_key():
    """إنشاء مفتاح تشفير من Master Key"""
    key = hashlib.sha256(MASTER_KEY).digest()
    return base64.urlsafe_b64encode(key)

def encrypt_data(data):
    """تشفير البيانات"""
    try:
        key = generate_encryption_key()
        f = Fernet(key)
        encrypted = f.encrypt(data.encode())
        return base64.b64encode(encrypted).decode()
    except Exception as e:
        return None

def decrypt_data(encrypted_data):
    """فك تشفير البيانات"""
    try:
        key = generate_encryption_key()
        f = Fernet(key)
        decoded = base64.b64decode(encrypted_data.encode())
        decrypted = f.decrypt(decoded)
        return decrypted.decode()
    except Exception as e:
        return None

# مسار قاعدة بيانات الـ License Keys (مجلد محمي)
LICENSES_DB_PATH = os.path.join("_secure_licenses", "licenses.json")

def load_licenses_db():
    """تحميل قاعدة بيانات الـ License Keys"""
    try:
        # إنشاء المجلد إذا لم يكن موجوداً
        db_dir = os.path.dirname(LICENSES_DB_PATH)
        if db_dir and not os.path.exists(db_dir):
            os.makedirs(db_dir, exist_ok=True)
        
        if os.path.exists(LICENSES_DB_PATH):
            with open(LICENSES_DB_PATH, "r", encoding="utf-8") as f:
                return json.load(f)
    except Exception:
        pass
    return {}

def save_licenses_db(data):
    """حفظ قاعدة بيانات الـ License Keys"""
    try:
        # إنشاء المجلد إذا لم يكن موجوداً
        db_dir = os.path.dirname(LICENSES_DB_PATH)
        if db_dir and not os.path.exists(db_dir):
            os.makedirs(db_dir, exist_ok=True)
        
        with open(LICENSES_DB_PATH, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        return True
    except Exception as e:
        return False

def verify_license_key(license_key, machine_id):
    """التحقق من صحة License Key"""
    licenses_db = load_licenses_db()
    
    # تنظيف الـ License Key المدخل
    clean_key = license_key.replace('-', '').replace(' ', '').upper()
    
    # البحث في قاعدة البيانات
    for key_id, license_data in licenses_db.items():
        # تنظيف key_id من قاعدة البيانات أيضاً
        clean_key_id = key_id.replace('-', '').replace(' ', '').upper()
        if clean_key_id == clean_key:
            # التحقق من تاريخ الانتهاء
            if 'expiry_date' in license_data:
                expiry = datetime.fromisoformat(license_data['expiry_date'])
                if datetime.now() > expiry:
                    return False, "License expired"
            
            # التحقق من عدد المحاولات
            if 'max_attempts' in license_data:
                used_attempts = license_data.get('used_attempts', 0)
                if used_attempts >= license_data['max_attempts']:
                    return False, "Maximum attempts reached"
            
            # التحقق من الأجهزة المستخدمة
            used_machines = license_data.get('used_machines', [])
            if machine_id in used_machines:
                return False, "License already used on this machine"
            
            # التحقق من المميزات
            features = license_data.get('features', {})
            
            return True, {
                'license_id': key_id,
                'expiry_date': license_data.get('expiry_date'),
                'max_attempts': license_data.get('max_attempts'),
                'used_attempts': license_data.get('used_attempts', 0),
                'features': features,
                'license_data': license_data
            }
    
    return False, "Invalid license key"

def verify_with_server(license_key, machine_id):
    """التحقق من الخادم (اختياري)"""
    if not USE_SERVER:
        return None
    
    try:
        response = requests.post(SERVER_URL, json={
            'license_key': license_key,
            'machine_id': machine_id
        }, timeout=5)
        
        if response.status_code == 200:
            return response.json()
        return None
    except Exception:
        return None

def activate_license(license_key, machine_id):
    """تفعيل License Key"""
    # التحقق المحلي
    is_valid, result = verify_license_key(license_key, machine_id)
    
    if not is_valid:
        return False, result
    
    # التحقق من الخادم (إذا كان مفعلاً)
    if USE_SERVER:
        server_result = verify_with_server(license_key, machine_id)
        if server_result and not server_result.get('valid', False):
            return False, "Server verification failed"
    
    # تحديث قاعدة البيانات
    licenses_db = load_licenses_db()
    license_data = result['license_data']
    
    # إضافة الجهاز الحالي
    if 'used_machines' not in license_data:
        license_data['used_machines'] = []
    
    if machine_id not in license_data['used_machines']:
        license_data['used_machines'].append(machine_id)
    
    # زيادة عدد المحاولات المستخدمة
    license_data['used_attempts'] = license_data.get('used_attempts', 0) + 1
    
    # حفظ معلومات التفعيل
    license_data['last_activation'] = datetime.now().isoformat()
    license_data['last_machine'] = machine_id
    
    # حفظ قاعدة البيانات
    licenses_db[result['license_id']] = license_data
    save_licenses_db(licenses_db)
    
    # حفظ الترخيص المحلي
    local_data = {
        'license_key': license_key,
        'machine_id': machine_id,
        'activated_date': datetime.now().isoformat(),
        'expiry_date': result.get('expiry_date'),
        'features': result.get('features', {})
    }
    
    encrypted_data = encrypt_data(json.dumps(local_data))
    if encrypted_data:
        try:
            with open("license.dat", "w", encoding="utf-8") as f:
                f.write(encrypted_data)
        except Exception:
            pass
    
    return True, result

def load_local_license():
    """قراءة الترخيص المحلي"""
    try:
        if not os.path.exists("license.dat"):
            return None
        
        with open("license.dat", "r", encoding="utf-8") as f:
            encrypted_data = f.read().strip()
        
        decrypted = decrypt_data(encrypted_data)
        if decrypted:
            return json.loads(decrypted)
    except Exception:
        pass
    return None

def check_authorization():
    """التحقق من الترخيص"""
    machine_id = get_machine_id()
    local_license = load_local_license()
    
    if not local_license:
        return False, machine_id, None, None
    
    # التحقق من تاريخ الانتهاء
    if local_license.get('expiry_date'):
        expiry = datetime.fromisoformat(local_license['expiry_date'])
        if datetime.now() > expiry:
            return False, machine_id, None, "License expired"
    
    # التحقق من Machine ID
    if local_license.get('machine_id') != machine_id:
        return False, machine_id, None, "Machine ID mismatch"
    
    # التحقق من الخادم (في الخلفية)
    if USE_SERVER:
        def server_check():
            verify_with_server(local_license.get('license_key'), machine_id)
        threading.Thread(target=server_check, daemon=True).start()
    
    return True, machine_id, local_license, None

def show_license_dialog(machine_id, error_msg=None):
    """عرض نافذة إدخال License Key"""
    result = [False]
    
    def activate():
        entered_key = license_entry.get().strip()
        if not entered_key:
            messagebox.showerror("Error", "Please enter a license key!")
            return
        
        status_label.config(text="Verifying license...", fg="blue")
        dialog.update()
        
        is_valid, result_data = activate_license(entered_key, machine_id)
        
        if is_valid:
            result[0] = True
            dialog.destroy()
            messagebox.showinfo("Success", 
                f"License activated successfully!\n\n"
                f"Expiry: {result_data.get('expiry_date', 'Unlimited')}\n"
                f"Features: {', '.join(result_data.get('features', {}).keys())}")
        else:
            status_label.config(text=f"Error: {result_data}", fg="red")
            license_entry.delete(0, 'end')
    
    dialog = Tk()
    dialog.title("License Activation")
    dialog.geometry("550x400")
    dialog.resizable(False, False)
    
    # مركز النافذة
    dialog.update_idletasks()
    x = (dialog.winfo_screenwidth() // 2) - (550 // 2)
    y = (dialog.winfo_screenheight() // 2) - (400 // 2)
    dialog.geometry(f"550x400+{x}+{y}")
    
    Label(dialog, text="License Activation Required", 
          font=("Arial", 16, "bold")).pack(pady=15)
    
    if error_msg:
        Label(dialog, text=error_msg, 
              font=("Arial", 9), fg="red").pack(pady=5)
    
    Label(dialog, text="Your Machine ID:", 
          font=("Arial", 10, "bold")).pack(pady=(10, 5))
    
    machine_label = Label(dialog, text=machine_id, 
                         font=("Consolas", 10, "bold"),
                         fg="#00d4ff", bg="#f0f0f0",
                         wraplength=500)
    machine_label.pack(pady=5)
    
    Label(dialog, text="Enter License Key:", 
          font=("Arial", 10)).pack(pady=(15, 5))
    
    license_entry = Entry(dialog, font=("Consolas", 11), width=40)
    license_entry.pack(pady=5)
    license_entry.focus()
    
    status_label = Label(dialog, text="", font=("Arial", 9))
    status_label.pack(pady=5)
    
    Button(dialog, text="Activate License", command=activate, 
           width=25, height=2, font=("Arial", 11, "bold"),
           bg="#00d4ff", fg="white", cursor="hand2").pack(pady=15)
    
    Label(dialog, text="Contact developer for license key", 
          font=("Arial", 8), fg="#888888").pack(pady=5)
    
    license_entry.bind('<Return>', lambda e: activate())
    dialog.protocol("WM_DELETE_WINDOW", lambda: dialog.destroy())
    dialog.mainloop()
    
    return result[0]

def show_license_info():
    """عرض معلومات الترخيص الحالي"""
    local_license = load_local_license()
    machine_id = get_machine_id()
    
    info_window = Tk()
    info_window.title("License Information")
    info_window.geometry("600x450")
    
    Label(info_window, text="License Information", 
          font=("Arial", 14, "bold")).pack(pady=10)
    
    text_area = scrolledtext.ScrolledText(info_window, 
                                         width=70, height=18,
                                         font=("Consolas", 10))
    text_area.pack(padx=10, pady=10, fill="both", expand=True)
    
    if local_license:
        expiry = local_license.get('expiry_date', 'Unlimited')
        features = local_license.get('features', {})
        
        info_text = f"""
Machine ID: {machine_id}

License Status: ACTIVE

Expiry Date: {expiry}

Features:
"""
        for feature, value in features.items():
            info_text += f"  - {feature}: {value}\n"
        
        info_text += f"\nActivated: {local_license.get('activated_date', 'Unknown')}"
    else:
        info_text = "No license activated."
    
    text_area.insert("1.0", info_text)
    text_area.config(state="disabled")
    
    Button(info_window, text="Close", command=info_window.destroy,
           width=15).pack(pady=10)
    
    info_window.mainloop()
