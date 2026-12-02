import pathlib
R = pathlib.Path(__file__).parent / "projects"
META = [
("p1","Users API: مستخدمون وتسجيل دخول","👤","واجهة تسجل المستخدمين وتخزن كلمات المرور مشفرة وتتحقق من الدخول.",
 ["تسجيل مستخدم جديد مع منع تكرار البريد","تخزين كلمة المرور كـ Hash مع salt","تسجيل الدخول","عرض وحذف المستخدمين دون إرجاع كلمة المرور"],
 "fastapi pydantic", "main.py", "test_main.py"),
("p2","Notes API: تطبيق ملاحظات","📝","ملاحظات مع بحث وتثبيت وتقسيم صفحات.",
 ["إنشاء ملاحظة بعنوان إلزامي","بحث نصي في العنوان والمحتوى","تثبيت الملاحظات في الأعلى","تعديل جزئي PATCH وحذف","Pagination"],
 "fastapi pydantic", "main.py", "test_main.py"),
("p3","Tasks API: إدارة المهام","✅","لوحة مهام بحالات todo/doing/done وإحصائيات.",
 ["إضافة مهمة بتاريخ استحقاق اختياري","نقل المهمة بين الحالات مع التحقق","فلترة حسب الحالة","إحصائيات بالأعداد"],
 "fastapi pydantic", "main.py", "test_main.py"),
("p4","Shop API: متجر وطلبات","🛒","منتجات ومخزون وطلبات بحساب السعر على السيرفر.",
 ["إدارة منتجات بسعر ومخزون","طلب متعدد العناصر","التحقق من المخزون والخصم بعد نجاح كل الفحوص","حفظ سعر وقت الشراء","دفع الطلب مرة واحدة"],
 "fastapi pydantic", "main.py", "test_main.py"),
("p5","Students API: نظام طلاب ودرجات","🎓","طلاب ودرجات وتقرير بالمتوسط.",
 ["إضافة طلاب وفلترة بالصف","إضافة درجات بين 0 و100","تقرير فردي بالمتوسط","فحص وجود الطالب"],
 "fastapi pydantic", "main.py", "test_main.py"),
("p6","Chat: دردشة فورية بغرف","💬","غرف دردشة WebSocket مع سجل آخر الرسائل.",
 ["الانضمام لغرفة باسم","بث الرسالة لكل المتصلين","رسائل نظام عند الدخول والخروج","سجل آخر 20 رسالة للمنضم الجديد","حد 500 حرف للرسالة"],
 "fastapi uvicorn[standard]", "main.py", "test_main.py"),
("p7","Uploads: رفع الملفات بأمان","📤","رفع صور وPDF مع تحقق من النوع الحقيقي والحجم.",
 ["قبول png/jpg/pdf فقط عبر Magic Bytes","حد أقصى للحجم","أسماء عشوائية","منع الخروج من مجلد الرفع","عرض وحذف الملف"],
 "fastapi uvicorn python-multipart", "main.py", "test_main.py"),
("p8","Subscriptions: نظام اشتراكات","💳","خطط اشتراك وفحص الصلاحية بالتواريخ.",
 ["خطط free/pro/year","حساب تاريخ الانتهاء","فحص الفعالية في وقت معين","رفض الخطط غير المعروفة"],
 "fastapi pydantic", "main.py", "test_main.py"),
("p9","App Manager: إدارة تطبيقات Android وتحديثاتها","📱","كتالوج تطبيقات وإصدارات مع فحص تحديث إجباري من داخل التطبيق.",
 ["إضافة تطبيقات وإصدارات بمفتاح admin","رفض رقم إصدار لا يزيد","نقطة /update يستدعيها التطبيق","تحديث إجباري","عدّاد تنزيلات"],
 "fastapi pydantic", "main.py", "test_main.py"),
("p10","Telegram Bot: بوت مهام بـ Webhook","🤖","بوت يضيف مهاماً ويعرضها وينجزها عبر Webhook محمي بسر.",
 ["استقبال التحديثات على /webhook","التحقق من secret_token","أوامر /add /list /done","فصل منطق الأوامر لسهولة الاختبار"],
 "fastapi uvicorn requests", "bot.py", "test_bot.py"),
]
EXPL_MAIN = {
 "main.py":"الملف الرئيسي: التطبيق والمسارات ومنطق العمل وقاعدة البيانات. اقرأه من الأعلى للأسفل: الإعداد، ثم دوال الخدمة، ثم المسارات.",
 "bot.py":"البوت كله: مسار Webhook ودالة handle التي تحتوي منطق الأوامر منفصلاً عن الشبكة.",
 "test_main.py":"اختبارات pytest تستخدم TestClient وقاعدة مؤقتة. تغطي الحالة الناجحة وحالات الخطأ (409/422/404...).",
 "test_bot.py":"اختبار البوت: نستبدل send_message بدالة تسجل الردود، ونرسل تحديثات وهمية إلى /webhook.",
 "requirements.txt":"المكتبات المطلوبة. ثبّتها بـ pip install -r requirements.txt.",
}
out = []
for pid, title, icon, idea, reqs, deps, main, test in META:
    d = R / pid
    files = []
    tree_lines = [pid + "/"]
    for name in (main, "requirements.txt", test):
        if name == "requirements.txt":
            code = "\n".join(deps.split()) + "\npytest\nhttpx\n"
        else:
            code = (d / name).read_text()
        files.append({"path": name, "explain": EXPL_MAIN[name], "code": code, "lang": "text" if name.endswith(".txt") else "python"})
    tree = pid + "/\n  " + main + "\n  requirements.txt\n  " + test
    mod = main[:-3]
    run = ["python -m venv venv && source venv/bin/activate", "pip install -r requirements.txt",
           f"uvicorn {mod}:app --reload", "افتح http://127.0.0.1:8000/docs وجرّب الـ Endpoints"]
    if pid == "p9": run.insert(2, "export ADMIN_KEY=secret123")
    if pid == "p10": run.insert(2, "export BOT_TOKEN=... WEBHOOK_SECRET=...  # ثم setWebhook عبر Telegram مع secret_token")
    out.append(dict(id=pid, title=title, icon=icon, idea=idea, requirements=reqs, tree=tree, files=files, run=run,
        tests=["pytest -q", "يجب أن ينجح الاختبار بلا أخطاء (تم تشغيله فعلياً أثناء تجهيز هذا المشروع)"],
        result="بعد التشغيل تجد التوثيق التفاعلي على /docs وكل المسارات تعمل كما في الاختبارات. للنشر راجع المرحلة 9."))
(pathlib.Path(__file__).parent / "src" / "projects.py").write_text("PROJECT = " + repr(out) + "\n")
print(len(out))
