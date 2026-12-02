from h import *

LESSON = [
L("s8-kotlin", "s8", "ربط API بتطبيق Kotlin (Retrofit)", "Retrofit وCoroutines", 11, [
    CODE('interface Api {\n    @GET("notes") suspend fun notes(): List<Note>\n    @POST("notes") suspend fun add(@Body n: NoteIn): Note\n}\n\nval api = Retrofit.Builder().baseUrl("https://api.example.com/")\n    .addConverterFactory(GsonConverterFactory.create()).build().create(Api::class.java)\n\nviewModelScope.launch {\n    runCatching { api.notes() }\n        .onSuccess { state = it }\n        .onFailure { error = it.message }\n}', "kotlin"),
    LIST("أضف إذن INTERNET في AndroidManifest.", "HTTP غير مشفر ممنوع افتراضياً من Android 9، استخدم HTTPS.", "على المحاكي عنوان جهازك هو 10.0.2.2 وليس localhost.", "عالج حالات: تحميل، نجاح، خطأ."),
], [
    Q("عنوان جهازك من محاكي Android؟", ["10.0.2.2", "localhost", "127.0.0.1", "0.0.0.0"], 0, "localhost يشير للمحاكي نفسه."),
    Q("أي مكتبة شائعة لاستدعاء API؟", ["Retrofit", "Room", "Coil", "Hilt"], 0, "Retrofit."),
    Q("الإذن المطلوب؟", ["INTERNET", "CAMERA", "SMS", "GPS"], 0, "INTERNET."),
]),
L("s8-java-flutter", "s8", "Java وFlutter وReact Native", "نفس الـ API من أي منصة", 9, [
    P("الـ API لا يهمه من يستدعيه. إليك نفس طلب GET في ثلاث منصات."),
    CODE('// Flutter (package:http)\nfinal r = await http.get(Uri.parse("$base/notes"), headers: {"Authorization": "Bearer $token"});\nfinal list = jsonDecode(r.body) as List;', "dart"),
    CODE('// React Native\nconst r = await fetch(`${BASE}/notes`, { headers: { Authorization: `Bearer ${token}` } });\nconst list = await r.json();', "javascript"),
    CODE('// Java (OkHttp)\nRequest req = new Request.Builder().url(BASE + "/notes").header("Authorization", "Bearer " + token).build();\ntry (Response r = client.newCall(req).execute()) { String json = r.body().string(); }', "java"),
], [
    Q("هل يتغير الـ API حسب منصة العميل؟", ["لا", "نعم", "فقط في Flutter", "فقط Java"], 0, "نفس HTTP."),
    Q("أي دالة تحول JSON في Flutter؟", ["jsonDecode", "parseInt", "toJson فقط", "eval"], 0, "dart:convert."),
    Q("أين يوضع التوكن؟", ["Authorization header", "الرابط", "الجسم دائماً", "لا يوضع"], 0, "Header."),
]),
L("s8-web", "s8", "HTML وJavaScript", "fetch وCORS", 8, [
    CODE('<button onclick="load()">تحميل</button>\n<ul id="out"></ul>\n<script>\nasync function load() {\n  const r = await fetch("https://jsonplaceholder.typicode.com/todos?_limit=3");\n  const items = await r.json();\n  out.innerHTML = items.map(t => `<li>${t.title}</li>`).join("");\n}\n</script>', "html"),
    WARN("إن ظهر خطأ CORS فالحل في السيرفر (السماح بالـ Origin) وليس في كود الصفحة."),
    WARN("لا تضع بيانات المستخدم داخل innerHTML دون تعقيم (ثغرة XSS). استخدم textContent."),
], [
    Q("خطأ CORS يُحل في:", ["السيرفر", "الصفحة", "CSS", "المتصفح فقط"], 0, "السيرفر يسمح بالـ Origin."),
    Q("أي دالة للطلب؟", ["fetch", "print", "open", "get_json"], 0, "fetch."),
    Q("بديل آمن لـ innerHTML للنص؟", ["textContent", "eval", "document.write", "outerHTML"], 0, "يمنع XSS."),
]),
L("s8-telegram", "s8", "بوت Telegram يستخدم API", "Bot API بـ Python", 9, [
    P("بوت Telegram يستدعي HTTP API أيضاً. تحصل على token من BotFather. الطريقة الأبسط: Long Polling عبر getUpdates."),
    CODE('import time, requests\nTOKEN = "ضع-التوكن-هنا"      # من متغير بيئة في الإنتاج\nAPI = f"https://api.telegram.org/bot{TOKEN}"\noffset = 0\nwhile True:\n    r = requests.get(f"{API}/getUpdates", params={"timeout": 30, "offset": offset}).json()\n    for u in r["result"]:\n        offset = u["update_id"] + 1\n        msg = u.get("message")\n        if msg and "text" in msg:\n            requests.post(f"{API}/sendMessage", json={"chat_id": msg["chat"]["id"], "text": "وصلت: " + msg["text"]})\n    time.sleep(0.5)', "python"),
    WARN("توكن البوت كلمة مرور. من يملكه يتحكم بالبوت. لا ترفعه إلى GitHub."),
], [
    Q("من أين نحصل على توكن البوت؟", ["BotFather", "Google", "GitHub", "Play Store"], 0, "BotFather."),
    Q("ما getUpdates؟", ["جلب الرسائل الجديدة", "حذف البوت", "إرسال صورة", "تسجيل دخول"], 0, "Long polling."),
    Q("لماذا offset؟", ["لعدم تكرار المعالجة", "للسرعة", "للأمان", "للونه"], 0, "نتخطى المعالج."),
]),
L("s8-python", "s8", "استدعاء API من Python (requests)", "العميل بنفس لغة السيرفر", 7, [
    CODE('import requests\nr = requests.get("https://httpbin.org/get", params={"q": "api"}, timeout=10)\nr.raise_for_status()\nprint(r.status_code, r.json()["args"])\n\nr = requests.post("https://httpbin.org/post", json={"name": "Ali"}, headers={"Authorization": "Bearer X"}, timeout=10)\nprint(r.json()["json"])', "python"),
    TIP("ضع timeout دائماً، فالطلب بدونه قد ينتظر للأبد. واستخدم Session لإعادة استخدام الاتصال."),
], [
    Q("ماذا يفعل raise_for_status؟", ["يرمي استثناء عند 4xx/5xx", "يحذف", "يعيد المحاولة", "يطبع"], 0, "يكشف الأخطاء."),
    Q("لماذا timeout؟", ["لمنع الانتظار للأبد", "للجمال", "للتشفير", "لا فائدة"], 0, "حماية."),
    Q("كيف نرسل JSON؟", ["json=...", "text=...", "file=...", "url=..."], 0, "المعامل json."),
]),
]
