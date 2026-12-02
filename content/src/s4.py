from h import *

LESSON = [
L("s4-intro", "s4", "ما هي قواعد البيانات؟ SQL وSQLite وPostgreSQL", "لماذا لا يكفي ملف JSON وما الفرق بين المحركات", 8, [
    P("قاعدة البيانات (Database) نظام يخزن البيانات بشكل منظم ويسمح بالبحث والتعديل بسرعة وأمان مع دعم عدة مستخدمين في نفس الوقت. الملف النصي أو JSON ينهار عندما يكتب مستخدمان معاً أو تكبر البيانات."),
    TABLE(("", "SQLite", "PostgreSQL"), ("النوع", "ملف واحد داخل التطبيق", "سيرفر مستقل"), ("الإعداد", "لا شيء", "تثبيت وإعداد"), ("التزامن", "كتابة واحدة في اللحظة", "آلاف الاتصالات"), ("الاستخدام", "تجارب وتطبيقات الجوال وAPI صغير", "الإنتاج")),
    P("SQL (Structured Query Language) لغة الاستعلام القياسية: نفس الأوامر تقريباً تعمل على SQLite وPostgreSQL وMySQL."),
    TIP("في هذا المنهج نبدأ بـ SQLite لأنه لا يحتاج تثبيتاً، وننتقل لـ PostgreSQL في الإنتاج بتغيير سطر الاتصال فقط عبر SQLAlchemy."),
], [
    Q("أي محرك يخزن البيانات في ملف واحد بلا سيرفر؟", ["SQLite", "PostgreSQL", "Redis", "Kafka"], 0, "SQLite."),
    Q("أي محرك الأنسب للإنتاج متعدد المستخدمين؟", ["PostgreSQL", "ملف txt", "SQLite دائماً", "Excel"], 0, "PostgreSQL."),
    Q("ماذا يعني SQL؟", ["Structured Query Language", "Simple Question List", "Server Quick Link", "Secure Query Layer"], 0, "لغة الاستعلام المهيكلة."),
]),
L("s4-crud", "s4", "إنشاء الجداول وCRUD بـ SQL", "CREATE وINSERT وSELECT وUPDATE وDELETE بتجربة حقيقية", 12, [
    P("الجدول (Table) صفوف وأعمدة. لكل جدول مفتاح أساسي (Primary Key) يميز كل صف."),
    CODE('import sqlite3\ndb = sqlite3.connect(":memory:")\ndb.execute("""CREATE TABLE notes (\n    id INTEGER PRIMARY KEY AUTOINCREMENT,\n    title TEXT NOT NULL,\n    done INTEGER DEFAULT 0\n)""")\n# Create\ndb.execute("INSERT INTO notes (title) VALUES (?)", ("اشتري خبز",))\ndb.executemany("INSERT INTO notes (title, done) VALUES (?, ?)", [("ادرس API", 0), ("نم", 1)])\n# Read\nprint(db.execute("SELECT id, title, done FROM notes ORDER BY id").fetchall())\nprint(db.execute("SELECT COUNT(*) FROM notes WHERE done = 0").fetchone())\n# Update\ndb.execute("UPDATE notes SET done = 1 WHERE id = ?", (1,))\n# Delete\ndb.execute("DELETE FROM notes WHERE done = 1 AND id = 3")\nprint(db.execute("SELECT * FROM notes").fetchall())', "python", True),
    WARN("لا تبنِ الاستعلام بدمج نصوص المستخدم (f-string). استخدم دائماً علامات ? مع tuple لتفادي SQL Injection، وهو من أخطر ثغرات الويب."),
    CODE("-- مثال على الاختراق (لا تفعله):\nSELECT * FROM users WHERE name = '' OR '1'='1';", "sql"),
    TABLE(("العملية", "أمر SQL"), ("Create", "INSERT INTO"), ("Read", "SELECT"), ("Update", "UPDATE ... SET ... WHERE"), ("Delete", "DELETE FROM ... WHERE")),
    WARN("نسيان WHERE في UPDATE أو DELETE يغيّر أو يحذف كل الصفوف!"),
], [
    Q("أي أمر يقرأ البيانات؟", ["SELECT", "INSERT", "DROP", "ALTER"], 0, "SELECT."),
    Q("ما خطر دمج مدخلات المستخدم في نص SQL؟", ["SQL Injection", "بطء الشاشة", "ضغط الصور", "لا خطر"], 0, "قد يعدل المهاجم الاستعلام."),
    Q("ماذا يحدث لو كتبت DELETE FROM notes بدون WHERE؟", ["تُحذف كل الصفوف", "لا شيء", "يحذف صفاً واحداً", "خطأ دائماً"], 0, "بدون شرط تُحذف كلها."),
    QT("اكتب اسم الأمر الذي يضيف صفاً جديداً (بدون باقي الجملة، بالإنجليزية كلمتان)", "insert into", "INSERT INTO table ..."),
]),
L("s4-relations", "s4", "العلاقات بين الجداول وJOIN", "one-to-many وmany-to-many", 11, [
    P("بدل تكرار بيانات المستخدم في كل طلب، نضع المستخدمين في جدول والطلبات في جدول آخر ونربطهما بمفتاح أجنبي (Foreign Key)."),
    CODE('import sqlite3\ndb = sqlite3.connect(":memory:")\ndb.execute("PRAGMA foreign_keys = ON")\ndb.execute("CREATE TABLE users (id INTEGER PRIMARY KEY, name TEXT)")\ndb.execute("CREATE TABLE orders (id INTEGER PRIMARY KEY, user_id INTEGER REFERENCES users(id), total REAL)")\ndb.executemany("INSERT INTO users VALUES (?, ?)", [(1, "Ali"), (2, "Sara")])\ndb.executemany("INSERT INTO orders VALUES (?, ?, ?)", [(1, 1, 50.0), (2, 1, 20.0), (3, 2, 99.5)])\nrows = db.execute("""SELECT u.name, COUNT(o.id), SUM(o.total)\n    FROM users u JOIN orders o ON o.user_id = u.id\n    GROUP BY u.id ORDER BY u.id""").fetchall()\nprint(rows)\ntry:\n    db.execute("INSERT INTO orders VALUES (9, 77, 1.0)")\nexcept sqlite3.IntegrityError as e:\n    print("رفض:", e)', "python", True),
    TABLE(("العلاقة", "مثال", "التنفيذ"), ("1 إلى كثير", "مستخدم → طلبات", "مفتاح أجنبي في جدول الطلبات"), ("كثير إلى كثير", "طلاب ↔ مواد", "جدول وسيط يحوي المفتاحين")),
], [
    Q("ما وظيفة Foreign Key؟", ["ربط جدول بجدول آخر", "تشفير العمود", "ترتيب الصفوف", "حذف الجدول"], 0, "يربط ويحمي من قيم غير موجودة."),
    Q("كيف نمثل علاقة كثير إلى كثير؟", ["جدول وسيط", "عمود نصي", "ملف JSON", "لا يمكن"], 0, "جدول وسيط."),
    Q("ماذا يفعل JOIN؟", ["يجمع صفوفاً من جدولين", "يحذف جدولاً", "يرتب", "ينسخ قاعدة"], 0, "يدمج حسب شرط الربط."),
]),
L("s4-orm", "s4", "ORM وSQLAlchemy", "التعامل مع الجداول ككائنات Python", 12, [
    P("ORM (Object Relational Mapper) يحوّل الجداول إلى classes والصفوف إلى كائنات. SQLAlchemy أشهر ORM في Python."),
    CODE('from sqlalchemy import create_engine, select, String\nfrom sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, Session\n\nclass Base(DeclarativeBase):\n    pass\n\nclass Note(Base):\n    __tablename__ = "notes"\n    id: Mapped[int] = mapped_column(primary_key=True)\n    title: Mapped[str] = mapped_column(String(100))\n    done: Mapped[bool] = mapped_column(default=False)\n\nengine = create_engine("sqlite:///notes.db")   # PostgreSQL: postgresql://user:pw@host/db\nBase.metadata.create_all(engine)\n\nwith Session(engine) as db:\n    db.add(Note(title="اشتري خبز"))\n    db.commit()\n    notes = db.scalars(select(Note).where(Note.done == False)).all()\n    print([n.title for n in notes])', "python"),
    CODE('# الاتصال في FastAPI: dependency تعطي جلسة لكل طلب\nfrom fastapi import Depends\nfrom sqlalchemy.orm import sessionmaker\nSessionLocal = sessionmaker(bind=engine)\n\ndef get_db():\n    db = SessionLocal()\n    try:\n        yield db\n    finally:\n        db.close()\n\n@app.get("/notes")\ndef notes(db: Session = Depends(get_db)):\n    return db.scalars(select(Note)).all()', "python"),
    TIP("تغيير SQLite إلى PostgreSQL = تغيير سلسلة الاتصال فقط (وتثبيت psycopg2-binary)."),
], [
    Q("ما ORM؟", ["يحوّل الجداول إلى كائنات", "لغة تصميم", "نوع سيرفر", "مكتبة صور"], 0, "Object Relational Mapper."),
    Q("ما فائدة Depends(get_db)؟", ["جلسة قاعدة بيانات لكل طلب وإغلاقها", "تشفير", "نشر", "تسجيل دخول"], 0, "Dependency Injection."),
    Q("ما الذي نغيره للانتقال من SQLite إلى PostgreSQL؟", ["رابط الاتصال", "كل الكود", "لغة المشروع", "لا يمكن"], 0, "رابط الاتصال."),
]),
L("s4-alembic", "s4", "Alembic وتحديث هيكل قاعدة البيانات", "Migrations بدل حذف القاعدة", 9, [
    P("عندما تضيف عموداً لجدول فيه بيانات حقيقية لا يمكنك إعادة إنشاء القاعدة. Alembic يسجل التغييرات كـ Migrations قابلة للتطبيق والتراجع."),
    CODE("pip install alembic\nalembic init migrations\n# عدّل sqlalchemy.url في alembic.ini وtarget_metadata = Base.metadata في migrations/env.py\nalembic revision --autogenerate -m 'add notes.priority'\nalembic upgrade head      # تطبيق\nalembic downgrade -1      # تراجع خطوة", "bash"),
    CODE("def upgrade():\n    op.add_column('notes', sa.Column('priority', sa.Integer(), server_default='0', nullable=False))\n\ndef downgrade():\n    op.drop_column('notes', 'priority')", "python"),
    WARN("راجع الملف المولد دائماً قبل التطبيق، وخذ نسخة احتياطية قبل الترحيل على الإنتاج."),
], [
    Q("ما أمر تطبيق آخر Migration؟", ["alembic upgrade head", "alembic go", "alembic push", "alembic run"], 0, "upgrade head."),
    Q("لماذا لا نحذف القاعدة عند تغيير الجدول؟", ["لفقدان البيانات الحقيقية", "لأنها مجانية", "لا مشكلة", "لتسريعها"], 0, "نحافظ على البيانات."),
    Q("ماذا تحتوي دالة downgrade؟", ["التراجع عن التغيير", "إنشاء الجدول", "حذف المشروع", "تشفير"], 0, "تعكس upgrade."),
]),
]
