import itertools

# ---------------- FORMATTERS ----------------

def format_phone(phone: str) -> str:
    phone = phone.replace(" ", "")
    if len(phone) == 10:
        return f"{phone[:4]} {phone[4:]}"
    return phone


def format_card(card: str) -> str:
    card = card.replace(" ", "")
    if len(card) == 16:
        return f"{card[:4]} {card[4:8]} {card[8:12]} {card[12:]}"
    return card


# ---------------- PHONE GENERATION ----------------

# جدول الربط الذي أعطيتني
STAR_DEPENDENCY = {
    "5": ["4", "5", "6", "7", "8", "9", "1", "0", "2", "3"], 
    "6": ["5", "6", "7", "8", "9", "2", "1", "0", "1"], 
    "7": ["7", "8", "9", "6", "5", "4", "3", "2", "1", "0"],
}

def generate_from_pattern(pattern: str):
    """
    توليد الأرقام حسب القواعد:

    - الرقم الثاني: إذا كتبه المستخدم نلتزم به، وإذا كان * → 5/6/7
    - النجمة الأولى تعتمد على الرقم الثاني
    - باقي النجوم: 0-9
    - بدون تكرار
    - ترجع LIST
    """

    pattern = pattern.replace(" ", "")
    results = []

    # تحديد قيم الرقم الثاني
    if len(pattern) > 1 and pattern[1] != "*":
        seconds = [pattern[1]]
    else:
        seconds = ["5", "6", "7"]

    for second in seconds:

        pools = []
        first_star_used = False

        for i, ch in enumerate(pattern):

            # الرقم الثاني
            if i == 1:
                pools.append([second])

            elif ch == "*":

                # النجمة الأولى (الرقم الثالث فعليًا)
                if not first_star_used:
                    pools.append(STAR_DEPENDENCY.get(second, list("0123456789")))
                    first_star_used = True

                # باقي النجوم
                else:
                    pools.append(list("0123456789"))

            else:
                pools.append([ch])

        for combo in itertools.product(*pools):
            results.append("".join(combo))

    return results


# ---------------- EXPIRY DATE ----------------

def generate_expiry_date(pattern: str):
    """
    توليد تواريخ الانتهاء
    - **/** → جميع التواريخ من 01/25 إلى 12/29
      * للعام 25: فقط شهر 11 و 12
      * لباقي الأعوام (26-29): جميع الأشهر من 01 إلى 12
    - 01/* → 01/26, 01/27, ..., 01/29 (لأن 25 يحتاج فقط 11 و 12)
    - */25 → 11/25, 12/25 فقط
    - 01/25 → لا يتم توليده (لأن 25 يحتاج فقط 11 و 12)
    - 11/25 → 11/25 فقط
    """
    if not pattern or "*" not in pattern:
        # إذا كان النمط ثابت، نتحقق من القاعدة الخاصة
        pattern_clean = pattern.replace(" ", "")
        parts = pattern_clean.split("/")
        if len(parts) == 2:
            month = parts[0].strip()
            year = parts[1].strip()
            # إذا كان العام 25، نتحقق من أن الشهر 11 أو 12
            if year == "25" and month not in ["11", "12"]:
                return  # لا نولد هذا التاريخ
        yield pattern
        return
    
    # إزالة المسافات
    pattern = pattern.replace(" ", "")
    
    # تقسيم إلى شهر وسنة
    parts = pattern.split("/")
    if len(parts) != 2:
        yield pattern
        return
    
    month_pattern = parts[0].strip()
    year_pattern = parts[1].strip()
    
    # توليد السنوات
    if "*" in year_pattern:
        years = [f"{y:02d}" for y in range(25, 30)]  # 25-29
    else:
        years = [year_pattern]
    
    # توليد جميع التوليفات مع القاعدة الخاصة
    for year in years:
        if year == "25":
            # للعام 25: فقط شهر 11 و 12
            if "*" in month_pattern:
                # إذا كان النمط يحتوي على *، نولد فقط 11 و 12
                months = ["11", "12"]
            else:
                # إذا كان الشهر محدداً، نتحقق من أنه 11 أو 12
                if month_pattern in ["11", "12"]:
                    months = [month_pattern]
                else:
                    # إذا كان الشهر ليس 11 أو 12، نتخطاه
                    continue
        else:
            # لباقي الأعوام (26-29): جميع الأشهر من 01 إلى 12
            if "*" in month_pattern:
                months = [f"{m:02d}" for m in range(1, 13)]  # 01-12
            else:
                months = [month_pattern]
        
        # توليد التواريخ
        for month in months:
            yield f"{month}/{year}"


# دالة مساعدة لتوليد التواريخ (للاستخدام في main.py)
def generate_dates():
    """
    توليد جميع التواريخ الممكنة:
    - للعام 25: فقط 11/25 و 12/25
    - لباقي الأعوام (26-29): جميع الأشهر من 01 إلى 12
    """
    # العام 25: فقط شهر 11 و 12
    for month in [11, 12]:
        yield f"{month:02d}/25"
    
    # باقي الأعوام (26-29): جميع الأشهر
    for year in range(26, 30):
        for month in range(1, 13):
            yield f"{month:02d}/{year:02d}"

