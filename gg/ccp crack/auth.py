# -*- coding: utf-8 -*-
"""
نظام الحماية المتقدم
"""
from device_auth import check_authorization, show_license_dialog, show_license_info
from tkinter import messagebox

def show_password_dialog():
    """التحقق من الترخيص"""
    # التحقق من الترخيص
    is_authorized, machine_id, local_license, error_msg = check_authorization()
    
    if not is_authorized:
        # طلب التفعيل
        if not show_license_dialog(machine_id, error_msg):
            messagebox.showerror("Access Denied", 
                "License activation required!\n\nContact developer for license key.")
            return False
    
    return True

def show_license_info_dialog():
    """عرض معلومات الترخيص"""
    show_license_info()
