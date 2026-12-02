from h import *

LESSON = [
L("s5-signup", "s5", "إنشاء حساب وتشفير كلمات المرور (Hashing)", "لماذا لا نخزن كلمة المرور أبداً", 10, [
    P("لا تخزن كلمة المرور نفسها أبداً. نخزن بصمة (Hash) لا يمكن عكسها. عند الدخول نحسب بصمة المدخل ونقارنها. حتى لو سُرقت القاعدة لن يعرف المهاجم كلمات المرور."),
    LIST("Hash: دالة اتجاه واحد، نفس المدخل ينتج نفس البصمة.", "Salt: قيمة عشوائية تضاف لكل كلمة مرور فتختلف البصمة حتى لو تطابقت الكلمات.", "الخوارزميات المناسبة: bcrypt وargon2 وpbkdf2. لا تستخدم md5 ولا sha256 وحدهما."),
    CODE('import hashlib, hmac, os\n\ndef hash_password(pw: str) -> str:\n    salt = os.urandom(16)\n    dk = hashlib.pbkdf2_hmac("sha256", pw.encode(), salt, 200_000)\n    return f"{salt.hex()}${dk.hex()}"\n\ndef verify(pw: str, stored: str) -> bool:\n    salt, dk = stored.split("$")\n    calc = hashlib.pbkdf2_hmac("sha256", pw.encode(), bytes.fromhex(salt), 200_000)\n    return hmac.compare_digest(calc.hex(), dk)\n\nh = hash_password("MyPass123")\nprint(h[:20] + "...")\nprint(verify("MyPass123", h), verify("wrong", h))\nprint(hash_password("MyPass123") == h)   # False: salt مختلف', "python", True),
    CODE('@router.post("/register", status_code=201)\ndef register(body: RegisterIn, db: Session = Depends(get_db)):\n    if db.scalar(select(User).where(User.email == body.email)):\n        raise HTTPException(409, "email_taken")\n    user = User(email=body.email, pw_hash=hash_password(body.password))\n    db.add(user); db.commit()\n    return {"id": user.id}', "python"),
    WARN("لا تكتب رسالة خطأ تكشف هل البريد موجود أو كلمة المرور خاطئة بشكل منفصل عند الدخول. استخدم رسالة واحدة (bad_credentials)."),
], [
    Q("ماذا نخزن في القاعدة؟", ["Hash كلمة المرور مع salt", "كلمة المرور كما هي", "كلمة المرور مشفرة بمفتاح ثابت", "لا شيء"], 0, "نخزن بصمة لا يمكن عكسها."),
    Q("ما فائدة salt؟", ["اختلاف البصمة لنفس الكلمة", "تقصير الكلمة", "تسريع الدخول", "ضغط البيانات"], 0, "يمنع هجمات الجداول الجاهزة."),
    Q("أي خوارزمية مناسبة لكلمات المرور؟", ["bcrypt/argon2/pbkdf2", "md5", "base64", "crc32"], 0, "خوارزميات بطيئة مخصصة."),
    QT("هل يمكن عكس الـ Hash لاسترجاع الكلمة؟ (نعم/لا)", "لا|no", "الدالة اتجاه واحد."),
]),
L("s5-jwt", "s5", "تسجيل الدخول وJWT: Access وRefresh Tokens", "كيف يتعرف السيرفر عليك في كل طلب", 12, [
    P("JWT (JSON Web Token) نص موقّع يحمل بيانات (Claims) مثل رقم المستخدم وتاريخ الانتهاء. السيرفر يتحقق من التوقيع بمفتاحه السري دون الرجوع لقاعدة البيانات."),
    CODE("eyJhbGciOiJIUzI1NiJ9 . eyJzdWIiOiIxIiwiZXhwIjoxNzAwfQ . SflKxwRJSMeKKF2QT4fw\n   header (الخوارزمية)       payload (البيانات)        signature (التوقيع)", "text"),
    WARN("الـ payload مجرد Base64 وليس تشفيراً: يستطيع أي شخص قراءته. لا تضع فيه كلمات مرور أو بيانات سرية."),
    H("Access وRefresh"),
    TABLE(("", "Access Token", "Refresh Token"), ("العمر", "قصير 15-30 دقيقة", "طويل 7-30 يوماً"), ("يُرسل مع", "كل طلب Authorization: Bearer", "فقط لطلب /auth/refresh"), ("إن سُرق", "ضرره محدود بوقته", "نلغيه من القاعدة (Rotation)")),
    CODE('import jwt, datetime as dt   # pip install PyJWT\nSECRET = "change-me-long-random-secret"\n\ndef make(user_id, minutes):\n    now = dt.datetime.now(dt.timezone.utc)\n    return jwt.encode({"sub": str(user_id), "iat": now, "exp": now + dt.timedelta(minutes=minutes)}, SECRET, algorithm="HS256")\n\ntoken = make(7, 30)\nprint(jwt.decode(token, SECRET, algorithms=["HS256"])["sub"])\ntry:\n    jwt.decode(make(7, -1), SECRET, algorithms=["HS256"])\nexcept jwt.ExpiredSignatureError:\n    print("انتهت الصلاحية")', "python"),
    CODE('from fastapi import Depends, Header, HTTPException\n\ndef current_user(authorization: str = Header(None), db=Depends(get_db)):\n    if not authorization or not authorization.startswith("Bearer "):\n        raise HTTPException(401, "missing_token")\n    try:\n        data = jwt.decode(authorization[7:], SECRET, algorithms=["HS256"])\n    except jwt.PyJWTError:\n        raise HTTPException(401, "invalid_token")\n    return db.get(User, int(data["sub"]))\n\n@app.get("/me")\ndef me(user = Depends(current_user)):\n    return {"email": user.email}', "python"),
    TIP("هذا بالضبط ما يفعله backend هذه الأكاديمية. افتح backend/app/security.py في المشروع لترى الكود الكامل مع اختباراته."),
], [
    Q("هل payload داخل JWT مشفر؟", ["لا، مقروء ومحمي بالتوقيع فقط", "نعم دائماً", "نعم بـ AES", "حسب المتصفح"], 0, "Base64 وليس تشفيراً."),
    Q("لماذا Access Token عمره قصير؟", ["لتقليل ضرر سرقته", "لتوفير الذاكرة", "لتسريع الشبكة", "لا سبب"], 0, "ضرر محدود بالزمن."),
    Q("أين يوضع Access Token في الطلب؟", ["Authorization: Bearer", "Content-Type", "داخل URL دائماً", "Accept"], 0, "Bearer."),
    Q("ماذا نرد عندما يكون التوكن غير صالح؟", ["401", "404", "201", "301"], 0, "401 Unauthorized."),
]),
L("s5-roles", "s5", "الصلاحيات: Admin وUser وحماية الـ Endpoints", "Roles وDependencies", 9, [
    P("المصادقة (Authentication) = من أنت؟ التفويض (Authorization) = ماذا يُسمح لك؟ نخزن role لكل مستخدم ونفحصه في dependency."),
    CODE('def require_admin(user = Depends(current_user)):\n    if user.role != "admin":\n        raise HTTPException(403, "admin_only")\n    return user\n\n@app.delete("/admin/users/{uid}")\ndef delete_user(uid: int, admin = Depends(require_admin), db=Depends(get_db)):\n    ...', "python"),
    LIST("لا تعتمد على إخفاء الأزرار في التطبيق: المنع الحقيقي على السيرفر.", "تحقق من ملكية المورد: المستخدم يعدّل ملاحظاته هو فقط (note.user_id == user.id).", "أعطِ أقل صلاحية ممكنة (Least Privilege)."),
    WARN("ثغرة شائعة (IDOR): GET /orders/5 يرجع طلب أي مستخدم لأن السيرفر لا يفحص المالك."),
], [
    Q("ما الفرق بين 401 و403 هنا؟", ["401 بلا هوية، 403 هوية بلا صلاحية", "نفس الشيء", "العكس", "لا علاقة"], 0, "401 مجهول، 403 ممنوع."),
    Q("أين يجب فحص الصلاحيات؟", ["على السيرفر", "في الواجهة فقط", "في اللون", "في Git"], 0, "الواجهة يمكن تجاوزها."),
    Q("ما IDOR؟", ["الوصول لمورد غيرك بتغيير المعرّف", "نوع قاعدة بيانات", "مكتبة", "بروتوكول"], 0, "فحص الملكية مطلوب."),
]),
L("s5-protect", "s5", "Rate Limiting وCORS وحماية الـ API", "منع الإساءة وتحديد من يستدعي API", 10, [
    H("Rate Limiting"),
    P("تحديد عدد الطلبات لكل عميل في الدقيقة يمنع تخمين كلمات المرور واستنزاف السيرفر. عند التجاوز نرد 429."),
    CODE('import time\nfrom collections import defaultdict, deque\n\nhits = defaultdict(deque)\n\ndef allowed(ip: str, limit=5, window=60, now=None) -> bool:\n    now = time.monotonic() if now is None else now\n    q = hits[ip]\n    while q and now - q[0] > window:\n        q.popleft()\n    if len(q) >= limit:\n        return False\n    q.append(now)\n    return True\n\nprint([allowed("1.1.1.1", limit=3, now=i) for i in range(5)])', "python", True),
    P("على الإنتاج استخدم Redis أو مكتبة مثل slowapi حتى تتشارك كل نسخ السيرفر العدّاد."),
    H("CORS"),
    P("CORS (Cross-Origin Resource Sharing) قاعدة في المتصفح تمنع صفحة من موقع A من قراءة ردود موقع B إلا إذا سمح B. تطبيقات Android لا تتأثر به، لكن المواقع تتأثر."),
    CODE('from fastapi.middleware.cors import CORSMiddleware\napp.add_middleware(CORSMiddleware,\n    allow_origins=["https://myapp.com"],   # لا تترك * في الإنتاج مع الكوكيز\n    allow_methods=["GET", "POST", "PATCH", "DELETE"],\n    allow_headers=["Authorization", "Content-Type"])', "python"),
    H("قائمة حماية سريعة"),
    LIST("HTTPS دائماً.", "حد أقصى لحجم الطلب والملفات.", "تحقق من كل مدخل (Pydantic).", "لا ترجع تفاصيل الأخطاء الداخلية للعميل.", "المفاتيح في متغيرات بيئة وليس في الكود.", "سجّل محاولات الدخول الفاشلة."),
], [
    Q("ما الرمز عند تجاوز حد الطلبات؟", ["429", "404", "200", "403"], 0, "Too Many Requests."),
    Q("هل CORS يمنع تطبيق Android من استدعاء API؟", ["لا، هو قاعدة متصفح", "نعم دائماً", "فقط على HTTPS", "فقط على Wi-Fi"], 0, "قاعدة المتصفحات."),
    Q("أين نضع مفتاح JWT السري؟", ["متغير بيئة", "داخل APK", "في GitHub العام", "في Header"], 0, "لا تضع الأسرار في الكود."),
    QT("ما الرمز الذي يرده السيرفر عند تخطي الحد؟", "429", "429."),
]),
L("s5-sessions", "s5", "إدارة الجلسات وتسجيل الخروج واستعادة كلمة المرور", "إلغاء Refresh Token وRotation ورمز الاستعادة", 9, [
    LIST("نخزن Refresh Token (معرّف jti) في جدول: المستخدم، الانتهاء، revoked.", "عند /auth/refresh نلغي القديم ونصدر زوجاً جديداً (Rotation). إعادة استخدام قديم = مرفوض.", "تسجيل الخروج = revoked=True.", "تغيير كلمة المرور = إلغاء كل جلسات المستخدم."),
    H("استعادة كلمة المرور"),
    LIST("المستخدم يطلب /auth/forgot بالبريد.", "السيرفر يولّد رمزاً من 6 أرقام ويحفظ بصمته مع انتهاء 15 دقيقة، ويرسله بالبريد.", "المستخدم يرسل البريد والرمز وكلمة المرور الجديدة إلى /auth/reset.", "الرمز يعمل مرة واحدة."),
    CODE('import secrets, hashlib\ncode = f"{secrets.randbelow(1_000_000):06d}"\nstored = hashlib.sha256(code.encode()).hexdigest()   # نخزن البصمة لا الرمز\nprint(len(code), len(stored))', "python", True),
    TIP("نفس الرد سواء كان البريد موجوداً أم لا، حتى لا يعرف المهاجم من لديه حساب."),
], [
    Q("ما Rotation؟", ["إصدار Refresh جديد وإلغاء القديم", "تدوير الشاشة", "تغيير اللغة", "نسخ القاعدة"], 0, "كل استخدام يلغي القديم."),
    Q("لماذا نخزن بصمة رمز الاستعادة؟", ["لو سُرقت القاعدة لا يُستخدم", "للسرعة", "لا سبب", "للحجم"], 0, "مثل كلمات المرور."),
    Q("بعد تغيير كلمة المرور نفعل:", ["نلغي كل الجلسات", "لا شيء", "نحذف الحساب", "نعيد التشغيل"], 0, "نلغي الجلسات القديمة."),
]),
]
