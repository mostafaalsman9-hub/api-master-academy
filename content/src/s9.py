from h import *

LESSON = [
L("s9-env", "s9", "متغيرات البيئة والأسرار", "لا مفاتيح في الكود", 8, [
    CODE('import os\nSECRET = os.environ.get("JWT_SECRET")\nif not SECRET:\n    raise SystemExit("JWT_SECRET غير مضبوط")', "python"),
    CODE('# .env  (ضعه في .gitignore)\nJWT_SECRET=long-random-value\nDATABASE_URL=sqlite:///./app.db', "bash"),
    CODE('import secrets\nprint(len(secrets.token_urlsafe(48)) > 40)', "python", True),
    WARN("لو رفعت مفتاحاً إلى GitHub حتى للحظة، اعتبره مسرّباً وبدّله فوراً. الحذف من Git لا يمسح التاريخ."),
], [
    Q("أين نضع الأسرار؟", ["متغيرات بيئة", "الكود", "README", "APK"], 0, "خارج الكود."),
    Q("ملف .env يجب أن:", ["يوضع في .gitignore", "يُرفع", "يُنشر", "يُشارك"], 0, "لا يُرفع."),
    Q("بعد تسريب مفتاح:", ["نبدله فوراً", "نتجاهل", "نحذف الملف فقط", "ننتظر"], 0, "التاريخ يحتفظ به."),
]),
L("s9-git", "s9", "Git وGitHub الأساسيات", "حفظ الكود ومشاركته", 8, [
    CODE("git init\ngit add .\ngit commit -m \"first commit\"\ngit branch -M main\ngit remote add origin https://github.com/USER/REPO.git\ngit push -u origin main", "bash"),
    LIST("commit صغير برسالة واضحة.", ".gitignore للأسرار وملفات البناء.", "فرع (branch) لكل ميزة ثم دمج.", "الـ APK يوضع في Releases وليس داخل الكود."),
], [
    Q("أي أمر يحفظ تغييراً؟", ["git commit", "git push فقط", "git clone", "git init"], 0, "commit."),
    Q("أين نضع APK؟", ["GitHub Releases", "داخل src", "في .env", "في README"], 0, "Releases."),
    Q("ما فائدة .gitignore؟", ["استثناء الملفات من Git", "تسريع النت", "حذف الريبو", "تشفير"], 0, "يمنع رفع الأسرار."),
]),
L("s9-docker", "s9", "Docker", "تغليف التطبيق ليعمل في أي مكان", 10, [
    CODE('FROM python:3.11-slim\nWORKDIR /app\nCOPY requirements.txt .\nRUN pip install --no-cache-dir -r requirements.txt\nCOPY . .\nCMD ["sh", "-c", "uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000}"]', "dockerfile"),
    CODE("docker build -t myapi .\ndocker run -p 8000:8000 -e JWT_SECRET=abc myapi", "bash"),
    NOTE("الاستماع على 0.0.0.0 ضروري داخل الحاويات. 127.0.0.1 لا يُرى من خارجها."),
], [
    Q("أي host داخل Docker؟", ["0.0.0.0", "127.0.0.1", "localhost", "::1 فقط"], 0, "ليكون مرئياً."),
    Q("كيف نمرر سراً للحاوية؟", ["-e", "COPY .env علناً", "في الاسم", "لا يمكن"], 0, "متغير بيئة."),
    Q("ماذا يفعل EXPOSE/-p؟", ["يربط منفذ الحاوية بالجهاز", "يحذف", "يضغط", "يشفر"], 0, "ربط منافذ."),
]),
L("s9-hosting", "s9", "الاستضافة: المجاني مقابل المدفوع", "ما الذي تتوقعه فعلاً", 10, [
    P("الخطط المجانية تتغير شروطها. تحقق من الصفحة الرسمية قبل الاعتماد عليها. القواعد العامة:"),
    TABLE(("النوع", "الميزة", "القيد المعتاد"), ("PaaS مجاني (Render وأمثاله)", "نشر من GitHub بسهولة", "ينام بعد خمول وأول طلب بطيء، وقرص مؤقت"), ("VPS مدفوع", "تحكم كامل وثابت", "تدفع شهرياً وتدير الأمان بنفسك"), ("Serverless", "تدفع حسب الاستخدام", "قيود زمن التنفيذ وWebSocket")),
    LIST("قاعدة SQLite على قرص مؤقت تضيع: استخدم PostgreSQL مُدارة للمهم.", "فعّل HTTPS (توفره المنصات تلقائياً).", "نسخ احتياطي دوري للقاعدة.", "راقب السجلات (logs)."),
    TIP("هذا التطبيق يعمل دون سيرفر لكل الدروس والمحرر. السيرفر مطلوب فقط للحسابات والمزامنة ولوحة التحكم."),
], [
    Q("مشكلة الخطط المجانية؟", ["تنام بعد خمول", "ممنوعة", "لا HTTPS", "لا Python"], 0, "الاستيقاظ بطيء."),
    Q("لماذا لا نعتمد على SQLite في قرص مؤقت؟", ["تضيع البيانات", "بطيئة جداً", "ممنوعة", "لا تعمل"], 0, "القرص يُمسح."),
    Q("كيف نتحقق من شروط الخطة؟", ["الصفحة الرسمية", "تخمين", "فيسبوك", "لا نتحقق"], 0, "تتغير."),
]),
]
