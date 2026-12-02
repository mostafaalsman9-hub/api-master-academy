# API MASTER ACADEMY

تطبيق Android عربي (Kotlin + Jetpack Compose) لتعلم بناء الـ API والـ Backend من الصفر حتى الاحتراف.

## المحتوى
- 10 مراحل، 55 درساً، 177 سؤال اختبار (كل سؤال بشرح).
- محرر Python حقيقي يشغّل الكود على الجهاز (Chaquopy / Python 3.10).
- API Lab لتجربة الطلبات (GET/POST/PUT/PATCH/DELETE) مع Headers وBody وتوليد curl.
- 10 مشاريع كاملة (الفكرة، المتطلبات، شجرة الملفات، الكود الكامل، الشرح، التشغيل، الاختبارات).
  كود المشاريع في `content/projects/` وكل مشروع له اختبار pytest ناجح.
- 14 تحدياً يومياً يُتحقق من حلها بتشغيل الكود فعلياً.
- XP ومستويات وشارات وسلسلة أيام، المفضلة، الوضع الليلي/النهاري، RTL.
- حسابات ومزامنة وتحديث المحتوى عبر السيرفر (اختياري).
- مساعد ذكي عبر السيرفر أو بمفتاح المستخدم الخاص على جهازه (لا مفاتيح داخل الـ APK).

## ما يعمل بدون سيرفر
كل الدروس والمحرر وAPI Lab والمشاريع والتحديات والتقدم المحلي. السيرفر مطلوب فقط لـ: الحسابات، المزامنة بين الأجهزة، لوحة التحكم، تحديث المحتوى بلا تحديث APK، ومساعد AI عبر مفتاح السيرفر.

## بناء التطبيق
المتطلبات: JDK 17، Android SDK 34، Gradle 8.7.
```
gradle assembleDebug          # app/build/outputs/apk/debug
gradle testDebugUnitTest      # اختبارات المنطق وسلامة المحتوى
AMA_KEYSTORE=/path/ks.jks AMA_STOREPASS=... gradle assembleRelease
```
## إعادة توليد المحتوى
```
python3 content/build_content.py   # يتحقق من الأسئلة ويشغّل كل كود قابل للتشغيل ثم يكتب content.json
```
## السيرفر (backend/)
FastAPI: JWT مع تدوير Refresh، استعادة كلمة المرور، مزامنة التقدم، إدارة الدروس مع إصدارات، إحصائيات، بروكسي AI، Rate limiting، CORS، ولوحة تحكم ويب على `/admin`.
```
cd backend && pip install -r requirements.txt -r requirements-dev.txt
pytest -q                                   # 14 اختباراً
JWT_SECRET=... ADMIN_EMAIL=... ADMIN_PASSWORD=... uvicorn app.main:app
```
متغيرات اختيارية: `AI_API_KEY` و`AI_BASE_URL` و`AI_MODEL` (بدونها يرد /ai بـ 503 بصراحة)، وSMTP لإرسال رموز الاستعادة.
النشر: `Dockerfile` و`render.yaml` جاهزان. ثم ضع رابط السيرفر في إعدادات التطبيق.
