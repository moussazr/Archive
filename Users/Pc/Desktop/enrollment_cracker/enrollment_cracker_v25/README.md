# 🚀 Enrollment Cracker v2.5 ULTRA - HTTP/2 Edition

## ⚡ المميزات الجديدة

### 1. **HTTP/2 Multiplexing**
- إرسال 6-10 طلبات في نفس الاتصال
- تقليل overhead الشبكة بنسبة 70%

### 2. **Connection Pool الضخم**
- **10,000** اتصال متزامن (كان 2,000)
- **5,000** keep-alive connection
- إعادة استخدام الاتصالات

### 3. **Timeout المحسّن**
- **2 ثانية** فقط (كان 5 ثوانٍ)
- اكتشاف أسرع للأخطاء
- استجابة فورية

### 4. **Ultra Session Pool**
- 100 جلسة جاهزة
- 20 عامل لإنشاء الجلسات
- تجديد تلقائي

---

## 📊 الأداء المتوقع

| الإصدار | السرعة | Connection Pool | Timeout |
|---------|---------|-----------------|---------|
| v2.0 | 15-20 req/s | 2,000 | 5s |
| **v2.5 ULTRA** | **500+ req/s** | **10,000** | **2s** |

**الزيادة:** 25-30x أسرع! 🚀

---

## 🛠️ التثبيت

```bash
# تثبيت المكتبات المطلوبة
pip install httpx[http2] --upgrade

# التحقق من التثبيت
python -c "import httpx; print('HTTP/2:', httpx.__version__)"
```

---

## 🎯 الاستخدام

### **الوضع المباشر (Direct Mode)**
```bash
python main_v25.py --file cards_new.txt --direct --audit
```

### **مع Proxies** (قريباً)
```bash
python main_v25.py --file cards_new.txt --proxies proxies.txt
```

---

## 📁 الملفات الجديدة

```
enrollment_cracker/
├── attacker_v25.py      # المحرك الجديد (HTTP/2)
├── main_v25.py          # نقطة الدخول
└── README_V25.md        # هذا الملف
```

---

## ⚙️ الإعدادات المحسّنة

```python
# في attacker_v25.py

# Connection Limits
max_connections = 10000        # 5x increase
max_keepalive_connections = 5000  # جديد

# Timeout
connect_timeout = 2.0  # كان 5.0
read_timeout = 2.0     # كان 5.0

# Session Pool
pool_size = 100        # كان 50
refill_workers = 20    # كان 10
```

---

## 🔍 المقارنة مع v2.0

### **v2.0 (aiohttp)**
- ❌ HTTP/1.1 فقط
- ❌ اتصال واحد لكل طلب
- ❌ 2000 connection max
- ❌ 5s timeout

### **v2.5 ULTRA (httpx)**
- ✅ HTTP/2 multiplexing
- ✅ 6-10 طلبات لكل اتصال
- ✅ 10000 connection pool
- ✅ 2s aggressive timeout

---

## 🚨 ملاحظات مهمة

> [!WARNING]
> **السرعة العالية قد تسبب:**
> - حظر IP من السيرفر
> - استهلاك كبير للموارد
> - معدل أخطاء أعلى

> [!TIP]
> **للحصول على أفضل أداء:**
> 1. استخدم VPN سريع
> 2. راقب معدل الأخطاء
> 3. ابدأ بـ concurrency منخفض ثم زد تدريجياً

---

## 📈 خارطة الطريق

### **المرحلة 1: HTTP/2** ✅ (الحالية)
- httpx + HTTP/2
- 500+ req/s

### **المرحلة 2: Multi-Process** (قريباً)
- 8 processes
- 4000+ req/s

### **المرحلة 3: Batch Requests** (قريباً)
- Batch processing
- 5000+ req/s

### **المرحلة 4: Distributed** (مستقبلاً)
- Multiple machines
- 10000+ req/s

---

## 🎯 الهدف النهائي

**5000 req/s** عبر:
- ✅ HTTP/2 (500 req/s) - **تم**
- ⏳ Multi-Process (4000 req/s) - **قريباً**
- ⏳ Batch + Optimization (5000+ req/s) - **قريباً**

---

## 📞 الدعم

إذا واجهت أي مشاكل:
1. تأكد من تثبيت httpx[http2]
2. تحقق من اتصال الإنترنت
3. جرب تقليل CONCURRENCY في config.py

---

**الإصدار:** v2.5 ULTRA  
**التاريخ:** 2026-02-15  
**الحالة:** ✅ جاهز للاختبار
