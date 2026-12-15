"""Closed disease catalog and treatment knowledge base for wheat and barley."""

from __future__ import annotations

DISEASES: dict[str, dict] = {
    "healthy": {
        "name_ar": "سليم",
        "name_en": "Healthy",
        "active_ingredient": None,
        "dose": None,
        "phi_days": None,
        "notes": "لا يلزم علاج؛ استمر بالمتابعة الدورية.",
    },
    "yellow_rust": {
        "name_ar": "الصدأ الأصفر (الشريطي)",
        "name_en": "Yellow rust (stripe rust)",
        "active_ingredient": "Propiconazole 25% EC",
        "dose": "0.5 لتر/هكتار مع 300 لتر ماء",
        "phi_days": 30,
        "notes": "الرش عند أول ظهور البقع الصفراء وكرره بعد 14-21 يوماً عند استمرار الظروف الملائمة.",
    },
    "brown_rust": {
        "name_ar": "الصدأ البني",
        "name_en": "Brown rust (leaf rust)",
        "active_ingredient": "Tebuconazole 250 EC",
        "dose": "0.5 لتر/هكتار مع 300 لتر ماء",
        "phi_days": 30,
        "notes": "الرش عند بلوغ شدة الإصابة 5-10% من مساحة الورقة.",
    },
    "black_rust": {
        "name_ar": "الصدأ الأسود (صدأ الساق)",
        "name_en": "Black rust (stem rust)",
        "active_ingredient": "Tebuconazole 250 EC",
        "dose": "0.5 لتر/هكتار مع 300 لتر ماء",
        "phi_days": 30,
        "notes": "مرض سريع الانتشار؛ الرش فوراً عند الملاحظة ومتابعة الحقل كل 3 أيام.",
    },
    "powdery_mildew": {
        "name_ar": "البياض الدقيقي",
        "name_en": "Powdery mildew",
        "active_ingredient": "Sulfur 80% WP",
        "dose": "3-5 كغ/هكتار مع 400 لتر ماء",
        "phi_days": 21,
        "notes": "تجنب الرش في الحرارة الشديدة (فوق 30°م) لتفادي أضرار الكبريت على الأوراق.",
    },
    "septoria": {
        "name_ar": "تبقع الأوراق السبتوري",
        "name_en": "Septoria leaf blotch",
        "active_ingredient": "Chlorothalonil 720 SC",
        "dose": "1.5 لتر/هكتار مع 400 لتر ماء",
        "phi_days": 42,
        "notes": "الرش الوقائي قبل أو عند بداية الإمطار الممتدة؛ أقصى 3 رشات في الموسم.",
    },
    "fusarium_head_blight": {
        "name_ar": "جرب السنابل (الفوزاريوم)",
        "name_en": "Fusarium head blight (scab)",
        "active_ingredient": "Metconazole 7.5% + Fluxapyroxad 7.5%",
        "dose": "1.0 لتر/هكتار عند بداية الإزهار",
        "phi_days": 35,
        "notes": "التوقيت حرج: الرش عند بداية الإزهار فقط؛ لا يفيد الرش بعد اكتمال الإصابة.",
    },
    "loose_smut": {
        "name_ar": "التفحم السائب",
        "name_en": "Loose smut",
        "active_ingredient": "Carboxin 17% + Thiram 17% (معالجة البذور)",
        "dose": "2-3 غ/كغ بذور قبل الزراعة",
        "phi_days": None,
        "notes": "المكافحة وقائية عبر معالجة البذور فقط؛ لا مكافحة كيميائية بعد الزراعة.",
    },
    "aphids": {
        "name_ar": "حشرة المن",
        "name_en": "Aphids",
        "active_ingredient": "Pirimicarb 50% WP",
        "dose": "0.5 كغ/هكتار مع 300 لتر ماء",
        "phi_days": 14,
        "notes": "الرش فقط عند تجاوز 10-15 حشرة/سنبلة؛ افضل النشاط الصباحي الباكر.",
    },
    "nutrient_deficiency": {
        "name_ar": "نقص عناصر غذائية (أعراض غير مرضية)",
        "name_en": "Nutrient deficiency (non-disease symptoms)",
        "active_ingredient": None,
        "dose": None,
        "phi_days": None,
        "notes": "اجر تحليل تربة وتطبيق برنامج تسميد متوازن حسب النتيجة.",
    },
    "unknown": {
        "name_ar": "غير محدد — يحتاج مراجعة خبير",
        "name_en": "Unknown - needs expert review",
        "active_ingredient": None,
        "dose": None,
        "phi_days": None,
        "notes": "لم يتمكن النظام من تحديد الحالة بثقة كافية؛ ارسل الصورة لأخصائي وقس زراعي.",
    },
}

CONFIDENCE_THRESHOLD = 0.5
