from h import *

LESSON = [
L("s3-setup", "s3", "تثبيت Python والمكتبات وأول مشروع", "بيئة العمل venv وتثبيت FastAPI وتشغيل أول سيرفر", 9, [
    P("FastAPI إطار عمل (Framework) حديث وسريع لبناء APIs بـ Python، يعتمد على type hints ويولد توثيقاً تفاعلياً تلقائياً. نشغّله بسيرفر ASGI اسمه uvicorn."),
    H("1) تجهيز البيئة"),
    CODE("python --version          # يفضل 3.10 أو أحدث\nmkdir my_api && cd my_api\npython -m venv .venv\nsource .venv/bin/activate   # على Windows: .venv\\Scripts\\activate\npip install fastapi 'uvicorn[standard]'\npip freeze > requirements.txt", "bash"),
    NOTE("البيئة الافتراضية (venv) تعزل مكتبات كل مشروع عن غيره. اجعلها عادة في كل مشروع."),
    H("2) أول ملف main.py"),
    CODE('from fastapi import FastAPI\n\napp = FastAPI(title="My First API")\n\n@app.get("/")\ndef home():\n    return {"message": "مرحبا من FastAPI"}', "python"),
    H("3) التشغيل"),
    CODE("uvicorn main:app --reload", "bash"),
    P("افتح http://127.0.0.1:8000 فترى JSON، وافتح /docs لترى Swagger UI. الخيار --reload يعيد التشغيل عند حفظ الملف (للتطوير فقط)."),
    TIP("على Android يمكنك تشغيل هذا داخل Termux، أو على جهاز كمبيوتر أو سيرفر. المحرر داخل التطبيق يشغّل Python العادي لتجربة المنطق."),
], [
    Q("ما الأمر الذي يشغل تطبيق FastAPI اسمه app في الملف main.py؟", ["uvicorn main:app --reload", "python fastapi run", "fastapi.exe main", "pip run main"], 0, "uvicorn ملف:متغير."),
    Q("ما فائدة venv؟", ["عزل مكتبات المشروع", "تسريع الإنترنت", "تشفير الكود", "نشر الموقع"], 0, "كل مشروع بمكتباته."),
    Q("أي رابط يفتح توثيق Swagger التلقائي؟", ["/docs", "/swagger.exe", "/help", "/api/doc.html"], 0, "FastAPI يولد /docs و/redoc."),
]),
L("s3-get", "s3", "أول Endpoint واستخدام GET", "Path Parameters وQuery Parameters", 10, [
    CODE('from fastapi import FastAPI, HTTPException\n\napp = FastAPI()\nNOTES = {1: {"id": 1, "title": "أول ملاحظة"}, 2: {"id": 2, "title": "ثانية"}}\n\n@app.get("/notes")\ndef list_notes(limit: int = 10, q: str | None = None):\n    items = list(NOTES.values())\n    if q:\n        items = [n for n in items if q in n["title"]]\n    return items[:limit]\n\n@app.get("/notes/{note_id}")\ndef get_note(note_id: int):\n    if note_id not in NOTES:\n        raise HTTPException(status_code=404, detail="note_not_found")\n    return NOTES[note_id]', "python"),
    LIST("note_id داخل المسار = Path Parameter، والنوع int يتحقق تلقائياً (نص → 422).", "limit وq خارج المسار = Query Parameters: /notes?limit=1&q=أول.", "HTTPException يحول الخطأ إلى رد HTTP بالكود المطلوب."),
    TIP("جرّب /notes/abc: سيرد FastAPI بـ 422 لأنك أعلنت int."),
], [
    Q("ما نوع note_id في /notes/{note_id}؟", ["Path Parameter", "Query Parameter", "Header", "Cookie"], 0, "جزء من المسار."),
    Q("ماذا يرد FastAPI عند /notes/abc والنوع int؟", ["422", "200", "404", "500"], 0, "التحقق التلقائي يفشل → 422."),
    Q("كيف ترجع 404؟", ["raise HTTPException(404)", "return 404", "print(404)", "exit(404)"], 0, "ارفع HTTPException."),
]),
L("s3-post", "s3", "POST واستقبال البيانات مع Pydantic", "نماذج البيانات والتحقق التلقائي", 11, [
    P("Pydantic مكتبة تعرّف شكل البيانات بـ class. FastAPI يقرأ JSON الجسم (Body) ويحوله إلى كائن ويتحقق منه قبل أن يصل لدالتك."),
    CODE('from fastapi import FastAPI, status\nfrom pydantic import BaseModel, Field\n\napp = FastAPI()\nDB: list[dict] = []\n\nclass NoteIn(BaseModel):\n    title: str = Field(min_length=1, max_length=100)\n    body: str = ""\n    done: bool = False\n\nclass NoteOut(NoteIn):\n    id: int\n\n@app.post("/notes", response_model=NoteOut, status_code=status.HTTP_201_CREATED)\ndef create_note(note: NoteIn):\n    item = {"id": len(DB) + 1, **note.model_dump()}\n    DB.append(item)\n    return item', "python"),
    LIST("NoteIn: ما يرسله العميل. NoteOut: ما نرجعه (يضيف id).", "إرسال title فارغ يعطي 422 مع شرح الخطأ تلقائياً.", "response_model يضمن ألا يخرج حقل غير معلن (مثل كلمة المرور)."),
    P("ما يرسله العميل في مختبر API:"),
    CODE('POST /notes\nContent-Type: application/json\n\n{"title": "اشتري خبز", "done": false}', "text"),
    WARN("لا ترجع أبداً كائن المستخدم بحقل password_hash. اجعل لكل شيء نموذج إخراج منفصل."),
], [
    Q("ما وظيفة Pydantic في FastAPI؟", ["التحقق من البيانات وتحويلها", "تشفير الاتصال", "الاتصال بقاعدة البيانات", "رسم الواجهة"], 0, "يتحقق ويحوّل JSON إلى كائنات."),
    Q("لماذا response_model؟", ["للتحكم بما يخرج من API", "لتسريع السيرفر", "لتغيير المنفذ", "لتفعيل CORS"], 0, "يخفي الحقول الحساسة."),
    Q("الرد المناسب بعد إنشاء عنصر:", ["201", "200 فقط", "204", "301"], 0, "201 Created."),
    QT("ما اسم الكلاس الأب لنماذج Pydantic؟", "BaseModel", "class X(BaseModel)."),
]),
L("s3-validation", "s3", "التحقق من البيانات ومعالجة الأخطاء", "Field وvalidators ومعالجات الاستثناء", 10, [
    CODE('from fastapi import FastAPI, Request\nfrom fastapi.responses import JSONResponse\nfrom pydantic import BaseModel, EmailStr, Field, field_validator\n\napp = FastAPI()\n\nclass SignUp(BaseModel):\n    email: EmailStr\n    password: str = Field(min_length=8)\n    age: int = Field(ge=13, le=120)\n\n    @field_validator("password")\n    @classmethod\n    def has_digit(cls, v: str):\n        if not any(c.isdigit() for c in v):\n            raise ValueError("كلمة المرور يجب أن تحتوي رقماً")\n        return v\n\nclass NotFound(Exception):\n    def __init__(self, what: str):\n        self.what = what\n\n@app.exception_handler(NotFound)\ndef nf(request: Request, exc: NotFound):\n    return JSONResponse(status_code=404, content={"error": f"{exc.what} not found"})', "python"),
    P("EmailStr تتطلب تثبيت email-validator. ge=أكبر أو يساوي، le=أصغر أو يساوي."),
    TIP("شكل خطأ 422 في FastAPI: {\"detail\": [{\"loc\": [\"body\", \"email\"], \"msg\": \"...\", \"type\": \"...\"}]}. تعلّم قراءته لأنه يخبرك أي حقل فشل بالضبط."),
], [
    Q("ما معنى Field(ge=13)؟", ["القيمة >= 13", "القيمة == 13", "القيمة <= 13", "طول النص 13"], 0, "ge = greater or equal."),
    Q("كيف نرجع خطأ بصيغة مخصصة لاستثناء معين؟", ["exception_handler", "print", "try في المتصفح", "لا يمكن"], 0, "@app.exception_handler(MyError)."),
    Q("أي رمز يرجعه FastAPI عند فشل التحقق؟", ["422", "200", "401", "502"], 0, "Unprocessable Entity."),
]),
L("s3-routers", "s3", "Routers وتنظيم ملفات المشروع", "تقسيم المشروع إلى ملفات بدل ملف واحد", 9, [
    CODE("my_api/\n├── app/\n│   ├── main.py\n│   ├── config.py\n│   ├── database.py\n│   ├── models.py        # جداول قاعدة البيانات\n│   ├── schemas.py       # نماذج Pydantic\n│   ├── security.py\n│   └── routers/\n│       ├── notes.py\n│       └── users.py\n├── tests/\n├── requirements.txt\n└── .env", "text"),
    CODE('# app/routers/notes.py\nfrom fastapi import APIRouter\n\nrouter = APIRouter(prefix="/notes", tags=["notes"])\n\n@router.get("")\ndef list_notes():\n    return []\n\n# app/main.py\nfrom fastapi import FastAPI\nfrom app.routers import notes\n\napp = FastAPI()\napp.include_router(notes.router)', "python"),
    LIST("prefix يضاف لكل مسارات الملف.", "tags تجمّعها في /docs.", "قاعدة: ملف لكل مورد (Resource)."),
], [
    Q("ماذا يفعل prefix في APIRouter؟", ["يضيف بداية للمسارات", "يشفر الرد", "يغير المنفذ", "يحذف المسارات"], 0, "prefix='/notes'."),
    Q("أين نضع نماذج Pydantic عادة؟", ["schemas.py", "Dockerfile", ".env", "requirements.txt"], 0, "schemas.py مقابل models.py لقاعدة البيانات."),
    Q("كيف نضيف Router للتطبيق؟", ["app.include_router(router)", "app.add(router)", "import router", "run(router)"], 0, "include_router."),
]),
L("s3-docs", "s3", "التوثيق وSwagger UI", "كيف يولد FastAPI توثيقاً وكيف تجربه", 7, [
    P("FastAPI يولد مواصفة OpenAPI تلقائياً من الكود: JSON على /openapi.json، وواجهتان: Swagger UI على /docs وReDoc على /redoc."),
    LIST("اضغط Try it out على أي Endpoint، عدّل JSON، ثم Execute وشاهد الرد وcURL.", "للـ Endpoints المحمية اضغط Authorize وضع الـ Token.", "أضف وصفاً: @app.get('/x', summary='...', description='...') وresponses."),
    CODE('app = FastAPI(\n    title="Notes API",\n    version="1.0.0",\n    description="API لإدارة الملاحظات",\n)\n\n@app.get("/health", tags=["system"], summary="فحص الحالة")\ndef health():\n    """يرجع ok إذا كان السيرفر يعمل."""\n    return {"status": "ok"}', "python"),
    TIP("ما تكتبه داخل docstring يظهر في التوثيق. هكذا توثّق وتكتب الكود في الوقت نفسه."),
], [
    Q("ما رابط مواصفة OpenAPI JSON؟", ["/openapi.json", "/spec.xml", "/docs.json", "/api.yaml"], 0, "/openapi.json."),
    Q("ما فائدة Try it out في Swagger؟", ["تجربة الـ Endpoint مباشرة", "حذف الكود", "نشر الموقع", "تغيير اللغة"], 0, "تجرّب الطلب من المتصفح."),
    Q("من أين يأخذ FastAPI الوصف؟", ["من docstring ومعاملات الـ decorator", "من الإنترنت", "من ملف Word", "لا يوجد وصف"], 0, "من الكود نفسه."),
]),
]
