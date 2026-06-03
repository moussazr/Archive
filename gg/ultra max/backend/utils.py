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
    "5": ["4", "5", "6", "7"],
    "6": ["5", "6", "7", "9"],
    "7": ["7", "8", "9"],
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
    توليد تواريخ الانتهاء لسنتين فقط: 26 و 27
    يدعم:
    **/** , 01/* , */26 , 05/27
    """

    pattern = pattern.replace(" ", "")

    # ثابت بدون *
    if "*" not in pattern:
        return [pattern]

    parts = pattern.split("/")
    if len(parts) != 2:
        return []

    month_pattern, year_pattern = parts

    # السنوات فقط 26 و 27
    if "*" in year_pattern:
        years = ["26", "27"]
    else:
        if year_pattern not in ["26", "27"]:
            return []
        years = [year_pattern]

    results = []

    for year in years:

        if "*" in month_pattern:
            months = [f"{m:02d}" for m in range(1, 13)]
        else:
            months = [month_pattern]

        for m in months:
            if m.isdigit() and 1 <= int(m) <= 12:
                results.append(f"{m}/{year}")

    return results
