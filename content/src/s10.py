from h import *

LESSON = [
L("s10-version", "s10", "Versioning وPagination", "نسخ API وتقسيم النتائج", 9, [
    CODE('from fastapi import APIRouter, Query\nv1 = APIRouter(prefix="/v1")\n\n@v1.get("/items")\ndef items(page: int = Query(1, ge=1), size: int = Query(20, ge=1, le=100)):\n    return {"page": page, "size": size}', "python"),
    CODE('items = list(range(1, 46))\npage, size = 3, 20\nprint(items[(page - 1) * size : page * size])', "python", True),
    P("غيّر النسخة (/v2) عند أي تغيير يكسر التطبيقات القديمة، فمستخدمو التطبيقات لا يحدّثون كلهم فوراً."),
], [
    Q("لماذا Pagination؟", ["لعدم إرجاع الآلاف دفعة واحدة", "للألوان", "للتشفير", "لا فائدة"], 0, "أداء."),
    Q("متى نصدر /v2؟", ["عند تغيير يكسر القديم", "كل يوم", "أبداً", "عند الملل"], 0, "توافق."),
    Q("أي معامل لحد أقصى لـ size؟", ["le=100", "ge=0", "eq", "no"], 0, "le."),
]),
L("s10-cache", "s10", "Caching", "تسريع الردود", 8, [
    CODE('import time\n_cache = {}\n\ndef cached(key, ttl, compute, now=time.monotonic):\n    hit = _cache.get(key)\n    if hit and now() - hit[0] < ttl:\n        return hit[1], True\n    val = compute()\n    _cache[key] = (now(), val)\n    return val, False\n\nprint(cached("k", 60, lambda: 42))\nprint(cached("k", 60, lambda: 43))', "python", True),
    LIST("خزّن ما يُقرأ كثيراً ويتغير قليلاً.", "حدد زمن صلاحية (TTL).", "Redis عند تعدد النسخ.", "لا تخزن بيانات خاصة بمستخدم في كاش مشترك."),
], [
    Q("ما TTL؟", ["مدة صلاحية القيمة", "نوع قاعدة", "لغة", "خطأ"], 0, "Time To Live."),
    Q("أي بيانات تُخزن؟", ["كثيرة القراءة قليلة التغيير", "كلمات المرور", "كل شيء", "لا شيء"], 0, "هذا المناسب."),
    Q("أداة كاش موزعة؟", ["Redis", "Git", "Docker", "curl"], 0, "Redis."),
]),
L("s10-tasks", "s10", "المهام الخلفية (Background Tasks / Celery)", "لا تجعل المستخدم ينتظر", 9, [
    CODE('from fastapi import BackgroundTasks\n\ndef send_email(to: str): ...\n\n@app.post("/register")\ndef register(body: RegisterIn, bg: BackgroundTasks):\n    # ... حفظ المستخدم\n    bg.add_task(send_email, body.email)\n    return {"ok": True}', "python"),
    P("BackgroundTasks للأعمال الخفيفة داخل نفس العملية. للأعمال الثقيلة أو التي لا يجوز ضياعها استخدم Celery مع Redis."),
], [
    Q("مثال لمهمة خلفية؟", ["إرسال بريد", "فحص كلمة المرور", "قراءة JSON", "رد 404"], 0, "لا تؤخر الرد."),
    Q("للثقيل الحرج؟", ["Celery", "print", "قائمة", "لا شيء"], 0, "طابور دائم."),
    Q("هل BackgroundTasks تنجو من إعادة التشغيل؟", ["لا", "نعم", "دائماً", "بـ Docker"], 0, "داخل العملية."),
]),
L("s10-test", "s10", "اختبار الـ API (pytest)", "TestClient", 9, [
    CODE('from fastapi import FastAPI\nfrom fastapi.testclient import TestClient\n\napp = FastAPI()\n\n@app.get("/ping")\ndef ping():\n    return {"ok": True}\n\nc = TestClient(app)\nr = c.get("/ping")\nassert r.status_code == 200 and r.json() == {"ok": True}\nprint("test passed")', "python"),
    LIST("اختبر المسار الناجح والفاشل (401، 404، 422).", "قاعدة بيانات اختبار منفصلة.", "شغّل pytest قبل كل نشر."),
    TIP("backend هذه الأكاديمية فيه 14 اختباراً: شغّلها بـ pytest داخل مجلد backend."),
], [
    Q("أي أداة اختبار؟", ["pytest", "docker", "git", "curl فقط"], 0, "pytest."),
    Q("ماذا نختبر؟", ["الناجح والفاشل", "الناجح فقط", "لا شيء", "الألوان"], 0, "الحالتين."),
    Q("ما TestClient؟", ["عميل يستدعي التطبيق دون سيرفر فعلي", "قاعدة", "متصفح", "مكتبة رسم"], 0, "يختبر داخلياً."),
]),
L("s10-arch", "s10", "معمارية نظيفة وتنظيم المشروع", "Routers وServices وModels", 8, [
    CODE("app/\n  main.py        # تجميع الـ routers\n  routers/       # طبقة HTTP فقط\n  services/      # منطق العمل\n  models.py      # جداول\n  schemas.py     # Pydantic\n  security.py\ntests/", "text"),
    LIST("الـ router لا يحتوي منطقاً معقداً: يستدعي service.", "سجّل الأخطاء بدل الطباعة (logging).", "لا تكرر الكود: دوال مشتركة.", "وثّق في README كيف يُشغَّل المشروع."),
], [
    Q("وظيفة router؟", ["استقبال HTTP وتمريره", "حفظ كل المنطق", "التشفير", "الرسم"], 0, "طبقة رقيقة."),
    Q("أين منطق العمل؟", ["services", "main فقط", "README", ".env"], 0, "الفصل."),
    Q("بدل print نستخدم:", ["logging", "input", "eval", "exec"], 0, "سجلات."),
]),
]
