from h import *

LESSON = [
L("s2-vars", "s2", "المتغيرات وأنواع البيانات", "int وfloat وstr وbool وكيف تفحص النوع", 9, [
    P("المتغير (Variable) اسم يشير إلى قيمة في الذاكرة. في Python لا تعلن النوع، يُستنتج من القيمة."),
    CODE('age = 25            # int عدد صحيح\nprice = 19.99       # float عدد عشري\nname = "Omar"       # str نص\nis_admin = False    # bool منطقي\nprint(name, age, price, is_admin)\nprint(type(age), type(price), type(name), type(is_admin))', "python", True),
    H("التحويل بين الأنواع"),
    CODE('n = int("42") + 8\ntext = "العدد: " + str(n)\nprint(text)\nprint(float("3.5") * 2)\nprint(bool(0), bool("a"))', "python", True),
    H("f-strings"),
    CODE('user = "Sara"\nscore = 91.456\nprint(f"{user} حصلت على {score:.1f}")', "python", True),
    WARN("لا يمكنك جمع نص مع رقم مباشرة: 'a' + 1 يعطي TypeError. حوّل الرقم بـ str()."),
    TIP("أسماء المتغيرات: أحرف إنجليزية صغيرة مع شرطة سفلية user_name (snake_case)."),
], [
    Q("ما نوع القيمة 3.14؟", ["int", "float", "str", "bool"], 1, "الأعداد ذات الفاصلة float."),
    Q("ما ناتج int('7') + 3؟", ["73", "10", "خطأ", "'73'"], 1, "int('7') = 7 ثم 7 + 3 = 10."),
    Q("ماذا تطبع؟", ["7", "5", "خطأ", "'5'"], 1, "الناتج 5.", 'x = "5"\nprint(int(x))'),
    QT("ما اسم دالة فحص نوع القيمة في Python؟", "type", "الدالة type()."),
]),
L("s2-cond", "s2", "الشروط if وelif وelse", "اتخاذ القرارات في الكود", 8, [
    P("الشرط يجعل الكود يختار مساراً حسب قيمة منطقية. المسافة البادئة (Indentation) في Python جزء من الصياغة: 4 مسافات."),
    CODE('score = 75\nif score >= 90:\n    grade = "A"\nelif score >= 70:\n    grade = "B"\nelse:\n    grade = "C"\nprint(grade)', "python", True),
    TABLE(("العامل", "المعنى"), ("==", "يساوي"), ("!=", "لا يساوي"), ("> < >= <=", "مقارنات"), ("and or not", "منطقية"), ("in", "موجود داخل")),
    CODE('role = "admin"\nlogged = True\nif logged and role in ("admin", "editor"):\n    print("يمكنك التعديل")\nelse:\n    print("ممنوع")', "python", True),
    WARN("= للإسناد وليست للمقارنة. استخدم == في الشروط."),
], [
    Q("ما ناتج الكود؟", ["A", "B", "C", "لا شيء"], 1, "75 >= 70 فالفرع elif يعمل.", 'score = 75\nif score >= 90:\n    print("A")\nelif score >= 70:\n    print("B")\nelse:\n    print("C")'),
    Q("ما عامل المقارنة بالمساواة؟", ["=", "==", "=>", ":="], 1, "== للمقارنة و= للإسناد."),
    Q("ماذا يحدث إذا اختلفت المسافات البادئة؟", ["IndentationError أو سلوك مختلف", "لا شيء", "يعمل أسرع", "يتجاهلها Python"], 0, "المسافات تحدد الكتل في Python."),
]),
L("s2-loops", "s2", "الحلقات for وwhile", "التكرار وتمرير القوائم", 8, [
    CODE('for i in range(1, 4):\n    print("رقم", i)\n\nitems = ["a", "b", "c"]\nfor idx, item in enumerate(items):\n    print(idx, item)', "python", True),
    CODE('n = 3\nwhile n > 0:\n    print(n)\n    n -= 1\nprint("انطلق")', "python", True),
    P("break يوقف الحلقة، continue ينتقل للتكرار التالي."),
    CODE('for n in range(10):\n    if n % 2 == 0:\n        continue\n    if n > 7:\n        break\n    print(n)', "python", True),
    WARN("while True بدون break حلقة لا نهائية. في المحرر ستنتهي بعد 8 ثوانٍ بخطأ مهلة."),
], [
    Q("ماذا يطبع range(3)؟ (القيم)", ["0 1 2", "1 2 3", "0 1 2 3", "3"], 0, "range(3) من 0 إلى 2.", "for i in range(3): print(i)"),
    Q("ما وظيفة break؟", ["إيقاف الحلقة", "تخطي تكرار", "إعادة الحلقة", "حذف المتغير"], 0, "break يخرج من الحلقة."),
    QT("ما الدالة التي تعطيك الفهرس والعنصر معاً؟", "enumerate", "enumerate(items)."),
]),
L("s2-funcs", "s2", "الدوال", "تغليف الكود وإعادة استخدامه", 9, [
    CODE('def greet(name, greeting="مرحبا"):\n    """تحية للمستخدم"""\n    return f"{greeting} {name}"\n\nprint(greet("سارة"))\nprint(greet("علي", greeting="أهلاً"))', "python", True),
    H("*args و**kwargs"),
    CODE('def total(*nums):\n    return sum(nums)\n\ndef show(**info):\n    for k, v in info.items():\n        print(k, "=", v)\n\nprint(total(1, 2, 3))\nshow(name="Ali", age=20)', "python", True),
    TIP("الدوال في FastAPI هي نفسها Endpoints: كل Endpoint دالة، ولذلك نتقنها الآن."),
    WARN("لا تستخدم قائمة قابلة للتعديل كقيمة افتراضية def f(x=[]) لأنها تُشارك بين الاستدعاءات."),
], [
    Q("ما الكلمة المفتاحية لتعريف دالة؟", ["def", "func", "function", "fn"], 0, "def."),
    Q("ماذا ترجع دالة بدون return؟", ["None", "0", "''", "خطأ"], 0, "ترجع None."),
    Q("ماذا يطبع؟", ["6", "123", "خطأ", "None"], 0, "sum((1,2,3)) = 6.", "def total(*n):\n    return sum(n)\nprint(total(1, 2, 3))"),
]),
L("s2-coll", "s2", "القوائم والقواميس", "list وdict وtuple وset", 10, [
    CODE('langs = ["python", "kotlin"]\nlangs.append("js")\nprint(langs[0], langs[-1], len(langs))\nprint([x.upper() for x in langs])', "python", True),
    CODE('user = {"name": "Sara", "age": 22}\nuser["city"] = "Cairo"\nprint(user.get("phone", "غير موجود"))\nfor k, v in user.items():\n    print(k, v)\nprint(list(user.keys()))', "python", True),
    TABLE(("النوع", "صياغة", "تعديل؟"), ("list", "[1, 2]", "نعم"), ("tuple", "(1, 2)", "لا"), ("dict", '{"a": 1}', "نعم"), ("set", "{1, 2}", "نعم، بلا تكرار")),
    TIP("الـ dict يطابق كائن JSON تماماً، ولذلك سنستخدمه كثيراً."),
], [
    Q("كيف تقرأ مفتاحاً بأمان بقيمة افتراضية؟", ["d.get('k', 0)", "d['k']", "d(k)", "d.read(k)"], 0, "get لا يرفع KeyError."),
    Q("أي نوع لا يمكن تعديله؟", ["list", "dict", "tuple", "set"], 2, "tuple ثابت."),
    QT("ما الدالة التي تعطيك طول القائمة؟", "len", "len(list)."),
]),
L("s2-files", "s2", "التعامل مع الملفات وJSON", "القراءة والكتابة وحفظ JSON", 9, [
    CODE('import json\nnotes = [{"id": 1, "title": "أول"}, {"id": 2, "title": "ثان"}]\nwith open("notes.json", "w", encoding="utf-8") as f:\n    json.dump(notes, f, ensure_ascii=False, indent=2)\nwith open("notes.json", encoding="utf-8") as f:\n    back = json.load(f)\nprint(len(back), back[1]["title"])', "python", True),
    TIP("with يغلق الملف تلقائياً حتى عند حدوث خطأ."),
    WARN("حدد encoding='utf-8' دائماً مع العربية."),
], [
    Q("لماذا نستخدم with مع الملفات؟", ["لإغلاق الملف تلقائياً", "لتسريع الإنترنت", "للتشفير", "لا فائدة"], 0, "with يضمن الإغلاق."),
    Q("ما وضع فتح الملف للكتابة؟", ["'r'", "'w'", "'x'", "'d'"], 1, "'w' = write."),
    Q("ماذا تفعل json.dump؟", ["تكتب كائناً إلى ملف JSON", "تقرأ ملفاً", "تحذف ملفاً", "ترسل طلباً"], 0, "dump تكتب، load تقرأ."),
]),
L("s2-errors", "s2", "معالجة الأخطاء", "try وexcept وraise", 8, [
    CODE('def parse_age(text):\n    try:\n        age = int(text)\n    except ValueError:\n        return "رقم غير صالح"\n    if age < 0:\n        raise ValueError("العمر لا يكون سالباً")\n    return age\n\nprint(parse_age("30"))\nprint(parse_age("abc"))\ntry:\n    parse_age("-5")\nexcept ValueError as e:\n    print("خطأ:", e)', "python", True),
    TIP("في FastAPI سنحوّل الأخطاء إلى ردود HTTP مناسبة (400/404/422)."),
], [
    Q("أي كلمة تلتقط الخطأ؟", ["except", "catch", "rescue", "handle"], 0, "Python يستخدم try/except."),
    Q("ما وظيفة finally؟", ["تعمل دائماً", "تعمل عند الخطأ فقط", "تعمل عند النجاح فقط", "تلغي الخطأ"], 0, "finally تعمل في كل الحالات."),
    QT("ما الكلمة التي تُثير خطأً يدوياً؟", "raise", "raise ValueError(...)"),
]),
L("s2-oop", "s2", "البرمجة الكائنية OOP والمكتبات", "class وobject والاستيراد", 10, [
    CODE('class Account:\n    def __init__(self, owner, balance=0):\n        self.owner = owner\n        self.balance = balance\n    def deposit(self, amount):\n        if amount <= 0:\n            raise ValueError("المبلغ يجب أن يكون موجباً")\n        self.balance += amount\n        return self.balance\n\nacc = Account("Ali")\nprint(acc.deposit(50))\nprint(acc.owner, acc.balance)', "python", True),
    H("الوراثة"),
    CODE('class Account:\n    def __init__(self, owner):\n        self.owner = owner\n\nclass Admin(Account):\n    def describe(self):\n        return f"Admin {self.owner}"\n\nprint(Admin("Sara").describe())', "python", True),
    H("المكتبات"),
    CODE('import math, random, datetime\nprint(math.sqrt(16))\nprint(datetime.date(2026, 1, 1).year)\nprint(random.choice([1]))', "python", True),
    P("المكتبات الخارجية (مثل fastapi وrequests) تُثبَّت بـ pip install وتُستورد بنفس الطريقة."),
], [
    Q("ما اسم دالة البناء في class؟", ["__init__", "__start__", "constructor", "new"], 0, "__init__."),
    Q("ماذا تمثل self؟", ["الكائن نفسه", "اسم الكلاس", "المكتبة", "الملف"], 0, "self = الكائن الحالي."),
    Q("كيف تثبت مكتبة خارجية؟", ["pip install", "import install", "python get", "npm add"], 0, "pip install requests."),
]),
]
