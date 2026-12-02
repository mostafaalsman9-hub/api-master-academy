from h import *

LESSON = [
L("s6-upload", "s6", "استقبال الملفات في FastAPI", "UploadFile وmultipart/form-data", 9, [
    P("الملفات لا تُرسل كـ JSON بل بصيغة multipart/form-data. في FastAPI نستخدم UploadFile، وتحتاج مكتبة python-multipart."),
    CODE('from fastapi import FastAPI, UploadFile, File\nimport shutil, uuid, pathlib\n\napp = FastAPI()\nUP = pathlib.Path("uploads"); UP.mkdir(exist_ok=True)\n\n@app.post("/upload")\nasync def upload(file: UploadFile = File(...)):\n    ext = pathlib.Path(file.filename).suffix.lower()\n    name = f"{uuid.uuid4().hex}{ext}"     # لا نثق باسم الملف من العميل\n    with open(UP / name, "wb") as f:\n        shutil.copyfileobj(file.file, f)\n    return {"url": f"/files/{name}"}', "python"),
    CODE('curl -F "file=@photo.jpg" http://127.0.0.1:8000/upload', "bash"),
    WARN("لا تحفظ الملف باسمه الأصلي: قد يحتوي ../ للكتابة خارج المجلد أو يكرر اسم ملف آخر."),
], [
    Q("بأي صيغة تُرسل الملفات؟", ["multipart/form-data", "application/json", "text/plain", "xml فقط"], 0, "multipart."),
    Q("لماذا نولّد اسماً عشوائياً؟", ["لمنع التكرار والمسارات الخبيثة", "للجمال", "للسرعة", "لا سبب"], 0, "أمان وتفرد."),
    Q("أي نوع يمثل الملف في FastAPI؟", ["UploadFile", "FileJson", "Blob", "Bytes فقط"], 0, "UploadFile."),
]),
L("s6-validate", "s6", "التحقق من النوع والحجم", "لا تثق بامتداد الملف ولا بـ Content-Type", 9, [
    P("العميل قد يرسل ملف exe باسم photo.jpg. نتحقق من ثلاثة أشياء: الحجم، الامتداد المسموح، والبايتات الأولى (Magic Bytes) التي تحدد النوع الحقيقي."),
    CODE('MAGIC = {\n    b"\\xff\\xd8\\xff": "jpg",\n    b"\\x89PNG\\r\\n\\x1a\\n": "png",\n    b"%PDF-": "pdf",\n}\n\ndef detect(head: bytes):\n    for sig, kind in MAGIC.items():\n        if head.startswith(sig):\n            return kind\n    return None\n\nMAX = 5 * 1024 * 1024\n\ndef check(name: str, data: bytes):\n    if len(data) > MAX:\n        return "too_large"\n    kind = detect(data[:8])\n    if kind is None:\n        return "unsupported"\n    if not name.lower().endswith(kind):\n        return "extension_mismatch"\n    return "ok"\n\nprint(check("a.png", b"\\x89PNG\\r\\n\\x1a\\n" + b"0" * 10))\nprint(check("a.jpg", b"MZ\\x90" + b"0" * 10))\nprint(check("a.pdf", b"%PDF-1.4"))\nprint(check("a.png", b"%PDF-1.4"))', "python", True),
    TIP("للحجم: اقرأ الملف على أجزاء وأوقف القراءة عند تجاوز الحد، حتى لا تملأ الذاكرة بملف ضخم."),
], [
    Q("ما Magic Bytes؟", ["بايتات البداية التي تحدد النوع", "مفتاح تشفير", "اسم الملف", "حجمه"], 0, "توقيع الملف."),
    Q("هل Content-Type من العميل موثوق؟", ["لا", "نعم", "دائماً", "فقط للصور"], 0, "العميل يتحكم به."),
    Q("ما أول بايتات PDF؟", ["%PDF-", "MZ", "GIF", "PK"], 0, "%PDF-."),
]),
L("s6-serve", "s6", "تقديم الملفات وتخزينها (محلي أو سحابي)", "StaticFiles وS3 وحدود الاستضافة المجانية", 8, [
    CODE('from fastapi.staticfiles import StaticFiles\napp.mount("/files", StaticFiles(directory="uploads"), name="files")', "python"),
    TABLE(("الخيار", "المميزات", "العيوب"), ("قرص السيرفر", "سهل", "يُمسح في الاستضافات المجانية عند إعادة النشر"), ("S3 / R2 / Supabase Storage", "دائم وقابل للتوسع", "يحتاج حساباً وإعداداً"), ("قاعدة البيانات (BLOB)", "نسخة احتياطية مع القاعدة", "بطيء ويكبر الحجم")),
    WARN("الاستضافات المجانية غالباً قرصها مؤقت: الملفات تضيع بعد إعادة التشغيل. استخدم تخزيناً خارجياً للملفات المهمة."),
    NOTE("نخزن في القاعدة رابط الملف وبياناته (الحجم، النوع، صاحبه) وليس الملف نفسه."),
], [
    Q("مشكلة القرص في الاستضافة المجانية؟", ["مؤقت", "غالٍ", "مشفر", "بطيء دائماً"], 0, "يُمسح عند إعادة النشر."),
    Q("ماذا نخزن في القاعدة؟", ["رابط وبيانات الملف", "الملف كاملاً دائماً", "لا شيء", "كلمة المرور"], 0, "metadata."),
    Q("أي خدمة تخزين سحابي؟", ["S3", "SQLite", "Uvicorn", "Pydantic"], 0, "S3."),
]),
L("s6-android", "s6", "رفع صورة من تطبيق Android", "Multipart مع OkHttp", 8, [
    CODE('val body = MultipartBody.Builder().setType(MultipartBody.FORM)\n    .addFormDataPart("file", file.name, file.asRequestBody("image/jpeg".toMediaType()))\n    .build()\nval req = Request.Builder().url("$BASE/upload")\n    .header("Authorization", "Bearer $token").post(body).build()\nclient.newCall(req).execute().use { println(it.body?.string()) }', "kotlin"),
    LIST("اضغط الصورة قبل الرفع لتوفير البيانات.", "اعرض شريط تقدم.", "نفّذ الطلب خارج الـ Main Thread.", "تعامل مع انقطاع الشبكة وأعد المحاولة."),
], [
    Q("أي صنف يبني Multipart في OkHttp؟", ["MultipartBody", "FormBody", "JsonBody", "FileBody"], 0, "MultipartBody."),
    Q("أين ننفذ طلب الشبكة؟", ["خارج Main Thread", "في Main Thread", "في onDraw", "لا فرق"], 0, "تجنباً لتجميد الواجهة."),
    Q("لماذا نضغط الصورة؟", ["توفير بيانات ووقت", "للألوان", "للأمان", "لا فائدة"], 0, "حجم أقل."),
]),
]
