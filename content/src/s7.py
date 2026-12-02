from h import *

LESSON = [
L("s7-subs", "s7", "نظام الاشتراكات", "خطط وانتهاء ومنطق الصلاحية", 10, [
    P("الاشتراك سجل فيه المستخدم والخطة وتاريخ البداية والنهاية. المنطق الأهم: هل الاشتراك فعّال الآن؟ احسبها من التواريخ ولا تخزن حالة قد تتقادم."),
    CODE('from datetime import datetime, timedelta\n\nPLANS = {"free": 0, "pro": 30, "year": 365}\n\ndef subscribe(plan, start):\n    return {"plan": plan, "start": start, "end": start + timedelta(days=PLANS[plan])}\n\ndef active(sub, now):\n    return sub["plan"] == "free" or sub["start"] <= now < sub["end"]\n\ns = subscribe("pro", datetime(2026, 1, 1))\nprint(active(s, datetime(2026, 1, 15)), active(s, datetime(2026, 2, 5)))', "python", True),
    WARN("الدفع الحقيقي يتم عبر مزود (Stripe/Paymob) وwebhook يؤكد العملية. لا تفعّل الاشتراك بناء على طلب من التطبيق فقط."),
], [
    Q("كيف نحدد أن الاشتراك فعّال؟", ["مقارنة التواريخ", "سؤال المستخدم", "الاسم", "عدد الطلبات"], 0, "نحسبها من التواريخ."),
    Q("من يؤكد الدفع؟", ["webhook من مزود الدفع", "التطبيق", "المستخدم", "لا أحد"], 0, "التطبيق قابل للتلاعب."),
    Q("لماذا لا نخزن 'active' ثابتة؟", ["قد تتقادم", "تكبر القاعدة", "ممنوع", "لا سبب"], 0, "الحالة تتغير مع الزمن."),
]),
L("s7-notify", "s7", "الإشعارات (FCM)", "Push Notifications من السيرفر", 8, [
    LIST("التطبيق يسجل في Firebase ويحصل على token.", "يرسل token للسيرفر ويحفظه مع المستخدم.", "السيرفر يرسل عبر Firebase Admin SDK (يحتاج حساب Firebase مجاني).", "احذف tokens غير الصالحة عند رد الخطأ."),
    CODE('import firebase_admin\nfrom firebase_admin import credentials, messaging\nfirebase_admin.initialize_app(credentials.Certificate("service-account.json"))\n\nmessaging.send(messaging.Message(\n    token=device_token,\n    notification=messaging.Notification(title="درس جديد", body="تم إضافة درس FastAPI")))', "python"),
    WARN("ملف service-account سري: لا ترفعه إلى GitHub."),
], [
    Q("ماذا يحتاج السيرفر لإرسال إشعار؟", ["token الجهاز", "كلمة مرور المستخدم", "IP", "رقم الهاتف فقط"], 0, "FCM token."),
    Q("هل نرفع service-account إلى GitHub؟", ["لا أبداً", "نعم", "أحياناً", "في README"], 0, "سر."),
    Q("ماذا نفعل بـ token غير صالح؟", ["نحذفه", "نتجاهله للأبد", "نعيد إرساله", "ننشره"], 0, "تنظيف."),
]),
L("s7-chat", "s7", "الدردشة الفورية بـ WebSocket", "اتصال مفتوح بدل طلب/رد", 10, [
    P("HTTP طلب ثم رد. الدردشة تحتاج أن يدفع السيرفر الرسائل فور وصولها: هذا هو WebSocket."),
    CODE('from fastapi import FastAPI, WebSocket, WebSocketDisconnect\napp = FastAPI()\n\nclass Room:\n    def __init__(self): self.clients = []\n    async def join(self, ws): await ws.accept(); self.clients.append(ws)\n    def leave(self, ws): self.clients.remove(ws)\n    async def broadcast(self, text):\n        for c in list(self.clients):\n            await c.send_text(text)\n\nroom = Room()\n\n@app.websocket("/ws")\nasync def ws_endpoint(ws: WebSocket):\n    await room.join(ws)\n    try:\n        while True:\n            await room.broadcast(await ws.receive_text())\n    except WebSocketDisconnect:\n        room.leave(ws)', "python"),
    TIP("لتشغيل أكثر من نسخة من السيرفر نحتاج Redis Pub/Sub لتوزيع الرسائل بينها."),
], [
    Q("لماذا WebSocket للدردشة؟", ["السيرفر يدفع الرسائل", "أسرع بالألوان", "أرخص", "أبسط دائماً"], 0, "اتصال ثنائي مفتوح."),
    Q("أي استثناء عند الانقطاع؟", ["WebSocketDisconnect", "KeyError", "ValueError", "None"], 0, "WebSocketDisconnect."),
    Q("ماذا نحتاج لتعدد النسخ؟", ["Redis Pub/Sub", "ملف نصي", "لا شيء", "Cookie"], 0, "نشر الرسائل بين النسخ."),
]),
L("s7-shop", "s7", "المتجر والطلبات", "السلة والسعر والمخزون", 11, [
    WARN("السعر يُحسب على السيرفر من القاعدة، وليس من التطبيق. وإلا يعدّله المستخدم إلى 1 جنيه."),
    CODE('PRODUCTS = {1: {"name": "كتاب", "price": 100, "stock": 5}, 2: {"name": "قلم", "price": 10, "stock": 0}}\n\ndef place_order(items):\n    total, lines = 0, []\n    for pid, qty in items:\n        p = PRODUCTS.get(pid)\n        if not p:\n            raise ValueError(f"المنتج {pid} غير موجود")\n        if qty < 1 or qty > p["stock"]:\n            raise ValueError(f"الكمية غير متاحة: {p[\'name\']}")\n        total += p["price"] * qty\n        lines.append((p["name"], qty))\n    for pid, qty in items:\n        PRODUCTS[pid]["stock"] -= qty      # الخصم بعد نجاح كل الفحوص\n    return {"lines": lines, "total": total}\n\nprint(place_order([(1, 2)]))\ntry:\n    place_order([(2, 1)])\nexcept ValueError as e:\n    print("خطأ:", e)\nprint(PRODUCTS[1]["stock"])', "python", True),
    LIST("جدول orders وorder_items مع حالة: pending → paid → shipped.", "نفّذ الطلب كله في Transaction واحدة.", "خزّن سعر المنتج وقت الشراء في order_items."),
], [
    Q("من يحسب السعر؟", ["السيرفر", "التطبيق", "المتصفح", "المستخدم"], 0, "حماية من التلاعب."),
    Q("لماذا Transaction؟", ["لنجاح الطلب كله أو فشله كله", "للسرعة", "للتصميم", "لا حاجة"], 0, "ذرّية."),
    Q("لماذا نخزن السعر في order_items؟", ["لأن السعر يتغير لاحقاً", "للشكل", "للحجم", "ممنوع"], 0, "نحفظ سعر وقت الشراء."),
]),
L("s7-admin", "s7", "لوحة التحكم والإحصائيات", "Dashboard لإدارة المحتوى والمستخدمين", 8, [
    P("لوحة التحكم تتحدث مع نفس الـ API بحساب admin. أمثلة إحصائيات: عدد المستخدمين، الجدد اليوم، أكثر الدروس إكمالاً."),
    CODE("SELECT date(created_at) AS day, COUNT(*) AS new_users\nFROM users GROUP BY day ORDER BY day DESC LIMIT 7;", "sql"),
    NOTE("في هذه الأكاديمية: افتح /admin من السيرفر لتعديل الدروس. التطبيق يجلب التحديثات بدون تحديث APK."),
], [
    Q("لوحة التحكم تتصل بـ:", ["نفس الـ API بحساب admin", "قاعدة البيانات مباشرة من المتصفح", "ملف محلي", "لا شيء"], 0, "عبر API محمي."),
    Q("أي استعلام يحسب المستخدمين الجدد يومياً؟", ["GROUP BY date", "DROP TABLE", "ALTER", "JOIN فقط"], 0, "تجميع بالتاريخ."),
    Q("كيف تتحدث الدروس بدون تحديث APK؟", ["التطبيق يجلبها من السيرفر", "إعادة تثبيت", "لا يمكن", "بالبريد"], 0, "مزامنة المحتوى."),
]),
]
