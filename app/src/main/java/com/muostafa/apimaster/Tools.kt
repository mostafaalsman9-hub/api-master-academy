package com.muostafa.apimaster

import android.util.Base64
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.BasicTextField
import androidx.compose.foundation.text.selection.SelectionContainer
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.SolidColor
import androidx.compose.ui.platform.LocalClipboardManager
import androidx.compose.ui.text.AnnotatedString
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.input.OffsetMapping
import androidx.compose.ui.text.input.TransformedText
import androidx.compose.ui.text.input.VisualTransformation
import androidx.compose.ui.text.style.TextDirection
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.chaquo.python.Python
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext

data class RunResult(val status: String, val stdout: String, val error: String, val ms: Int)

object PyRunner {
    suspend fun run(code: String, stdin: String, timeout: Double = 8.0): RunResult = withContext(Dispatchers.Default) {
        try {
            val m = Python.getInstance().getModule("runner")
            val r = m.callAttr("run", code, stdin, timeout).asMap()
            fun s(k: String) = r.entries.firstOrNull { it.key.toString() == k }?.value?.toString() ?: ""
            RunResult(s("status"), s("stdout"), s("error"), s("ms").toIntOrNull() ?: 0)
        } catch (e: Exception) {
            RunResult("error", "", "تعذر تشغيل بيئة Python: ${e.message}", 0)
        }
    }
}

val PY_EXAMPLES = listOf(
    "مرحبا" to "name = \"API MASTER\"\nprint(\"مرحبا\", name)\nprint(2 + 3 * 4)\n",
    "متغيرات وأنواع" to "age = 25            # int\nprice = 9.99        # float\nname = \"Ali\"        # str\nok = True           # bool\nfor v in (age, price, name, ok):\n    print(v, type(v).__name__)\n",
    "شروط وحلقات" to "for n in range(1, 11):\n    if n % 15 == 0:\n        print(n, \"FizzBuzz\")\n    elif n % 3 == 0:\n        print(n, \"Fizz\")\n    elif n % 5 == 0:\n        print(n, \"Buzz\")\n    else:\n        print(n)\n",
    "دوال" to "def area(w, h=1):\n    \"\"\"يحسب المساحة\"\"\"\n    return w * h\n\nprint(area(4, 5))\nprint(area(7))\nsquares = [x * x for x in range(6)]\nprint(squares)\n",
    "قوائم وقواميس" to "user = {\"name\": \"Sara\", \"age\": 22, \"skills\": [\"python\", \"api\"]}\nuser[\"city\"] = \"Cairo\"\nfor k, v in user.items():\n    print(k, \"=>\", v)\nprint(len(user[\"skills\"]))\n",
    "JSON" to "import json\ndata = {\"id\": 1, \"title\": \"درس\", \"tags\": [\"api\", \"json\"], \"done\": False}\ntext = json.dumps(data, ensure_ascii=False, indent=2)\nprint(text)\nback = json.loads(text)\nprint(back[\"tags\"][0])\n",
    "معالجة الأخطاء" to "def divide(a, b):\n    try:\n        return a / b\n    except ZeroDivisionError:\n        return \"لا يمكن القسمة على صفر\"\n    finally:\n        print(\"تمت المحاولة\")\n\nprint(divide(10, 2))\nprint(divide(1, 0))\n",
    "OOP" to "class Note:\n    def __init__(self, title, body=\"\"):\n        self.title = title\n        self.body = body\n    def to_dict(self):\n        return {\"title\": self.title, \"body\": self.body}\n\nn = Note(\"أول ملاحظة\", \"مرحبا\")\nprint(n.to_dict())\n",
    "ملفات" to "path = \"demo.txt\"\nwith open(path, \"w\", encoding=\"utf-8\") as f:\n    f.write(\"سطر 1\\nسطر 2\\n\")\nwith open(path, encoding=\"utf-8\") as f:\n    for line in f:\n        print(line.strip())\n",
    "SQLite حقيقية" to "import sqlite3\ndb = sqlite3.connect(\":memory:\")\ndb.execute(\"CREATE TABLE notes (id INTEGER PRIMARY KEY, title TEXT)\")\ndb.executemany(\"INSERT INTO notes (title) VALUES (?)\", [(\"a\",), (\"b\",), (\"c\",)])\nfor row in db.execute(\"SELECT id, title FROM notes WHERE id > 1\"):\n    print(row)\ndb.execute(\"UPDATE notes SET title='B' WHERE id=2\")\ndb.execute(\"DELETE FROM notes WHERE id=3\")\nprint(db.execute(\"SELECT * FROM notes\").fetchall())\n",
    "طلب HTTP حقيقي" to "import json, urllib.request\nurl = \"https://jsonplaceholder.typicode.com/todos/1\"\nwith urllib.request.urlopen(url, timeout=8) as r:\n    print(r.status)\n    print(json.loads(r.read()))\n",
    "Hash + HMAC" to "import hashlib, hmac, base64, json\nprint(hashlib.sha256(b\"password\").hexdigest())\nsig = hmac.new(b\"secret\", b\"payload\", hashlib.sha256).hexdigest()\nprint(sig)\nprint(base64.urlsafe_b64encode(json.dumps({\"user\": 1}).encode()).decode())\n",
    "مدخلات input" to "name = input(\"ما اسمك؟ \")\nn = int(input(\"رقم؟ \"))\nprint(f\"أهلا {name}، ضعف الرقم = {n * 2}\")\n",
)

private class Highlighter(val lang: String) : VisualTransformation {
    override fun filter(text: AnnotatedString) = TransformedText(highlight(text.text, lang), OffsetMapping.Identity)
}

@Composable
fun CodeEditor(value: String, onChange: (String) -> Unit, lang: String, modifier: Modifier = Modifier, minHeight: Int = 220) {
    val lines = value.count { it == '\n' } + 1
    val style = TextStyle(fontFamily = Mono, fontSize = 13.sp, lineHeight = 19.sp, color = Color(0xFFE8EAFF), textDirection = TextDirection.Ltr)
    Row(modifier.fillMaxWidth().heightIn(min = minHeight.dp).clip(RoundedCornerShape(14.dp)).background(Color(0xFF0D0F26)).padding(vertical = 10.dp)) {
        Text((1..lines).joinToString("\n"), style = style.copy(color = Color(0xFF5E6594), textDirection = TextDirection.Ltr), textAlign = androidx.compose.ui.text.style.TextAlign.End,
            modifier = Modifier.width(34.dp).padding(end = 6.dp))
        BasicTextField(value, onChange, textStyle = style, cursorBrush = SolidColor(Color.White), visualTransformation = Highlighter(lang), softWrap = false,
            modifier = Modifier.weight(1f).horizontalScroll(rememberScrollState()).padding(end = 10.dp))
    }
}

@Composable
fun PlaygroundScreen(initial: String? = null, onDone: () -> Unit = {}) {
    var code by remember { mutableStateOf(initial ?: PY_EXAMPLES[0].second) }
    var exIdx by remember { mutableStateOf(if (initial == null) 0 else -1) }
    var stdin by remember { mutableStateOf("") }
    var result by remember { mutableStateOf<RunResult?>(null) }
    var running by remember { mutableStateOf(false) }
    val scope = rememberCoroutineScope()
    val clip = LocalClipboardManager.current
    Column(Modifier.fillMaxSize().verticalScroll(rememberScrollState()).padding(16.dp), verticalArrangement = Arrangement.spacedBy(10.dp)) {
        Text("Code Playground 🐍", fontWeight = FontWeight.Bold, fontSize = 22.sp)
        Text("تشغيل Python حقيقي داخل هاتفك (Python 3.10) في بيئة معزولة، مع مهلة 8 ثوانٍ. بدون اتصال بالإنترنت ما عدا الأمثلة التي تستعمل HTTP.", color = MaterialTheme.colorScheme.onSurfaceVariant, fontSize = 13.sp)
        Row(Modifier.horizontalScroll(rememberScrollState()), horizontalArrangement = Arrangement.spacedBy(8.dp)) {
            PY_EXAMPLES.forEachIndexed { i, (t, c) -> Chip(t, selected = i == exIdx) { exIdx = i; code = c; result = null } }
        }
        CodeEditor(code, { code = it }, "python")
        OutlinedTextField(stdin, { stdin = it }, label = { Text("مدخلات input() — كل قيمة في سطر") }, modifier = Modifier.fillMaxWidth(), minLines = 1, maxLines = 3)
        Row(horizontalArrangement = Arrangement.spacedBy(8.dp), verticalAlignment = Alignment.CenterVertically) {
            GradButton(if (running) "جارٍ التشغيل…" else "▶ تشغيل", enabled = !running) {
                running = true
                scope.launch {
                    result = PyRunner.run(code, stdin)
                    running = false
                    Store.award("playground")
                }
            }
            Chip("نسخ الكود") { clip.setText(AnnotatedString(code)) }
            Chip("إعادة ضبط") { code = if (exIdx >= 0) PY_EXAMPLES[exIdx].second else (initial ?: ""); result = null }
        }
        result?.let { r ->
            SoftCard {
                Row(verticalAlignment = Alignment.CenterVertically) {
                    Text(when (r.status) { "ok" -> "✅ نجح"; "timeout" -> "⏱ انتهى الوقت"; else -> "❌ خطأ" }, fontWeight = FontWeight.Bold,
                        color = if (r.status == "ok") C.Green else C.Red)
                    Spacer(Modifier.weight(1f))
                    Text("${r.ms} ms", fontSize = 12.sp, color = MaterialTheme.colorScheme.onSurfaceVariant)
                }
                if (r.stdout.isNotEmpty()) {
                    Spacer(Modifier.height(6.dp)); Text("المخرجات", fontSize = 12.sp, color = MaterialTheme.colorScheme.onSurfaceVariant)
                    SelectionContainer { Text(r.stdout, fontFamily = Mono, fontSize = 13.sp, style = TextStyle(textDirection = TextDirection.Ltr)) }
                }
                if (r.error.isNotEmpty()) {
                    Spacer(Modifier.height(6.dp)); Text("الخطأ", fontSize = 12.sp, color = C.Red)
                    SelectionContainer { Text(r.error, fontFamily = Mono, fontSize = 12.sp, color = C.Red, style = TextStyle(textDirection = TextDirection.Ltr)) }
                }
                if (r.stdout.isEmpty() && r.error.isEmpty()) Text("(لا توجد مخرجات — استخدم print لعرض النتيجة)", fontSize = 13.sp)
            }
        }
    }
}

// ---------------------------------------------------------------- API Lab

private val METHODS = listOf("GET", "POST", "PUT", "PATCH", "DELETE")
val API_EXAMPLES = listOf(
    Triple("GET قائمة", "GET", "https://jsonplaceholder.typicode.com/posts?_limit=3" to ""),
    Triple("GET عنصر", "GET", "https://jsonplaceholder.typicode.com/posts/1" to ""),
    Triple("POST جديد", "POST", "https://jsonplaceholder.typicode.com/posts" to "{\n  \"title\": \"درس API\",\n  \"body\": \"مرحبا\",\n  \"userId\": 1\n}"),
    Triple("PUT استبدال", "PUT", "https://jsonplaceholder.typicode.com/posts/1" to "{\n  \"id\": 1,\n  \"title\": \"معدل\",\n  \"body\": \"نص\",\n  \"userId\": 1\n}"),
    Triple("PATCH تعديل جزئي", "PATCH", "https://jsonplaceholder.typicode.com/posts/1" to "{\n  \"title\": \"عنوان جديد\"\n}"),
    Triple("DELETE حذف", "DELETE", "https://jsonplaceholder.typicode.com/posts/1" to ""),
    Triple("httpbin: headers", "GET", "https://httpbin.org/headers" to ""),
    Triple("httpbin: Bearer", "GET", "https://httpbin.org/bearer" to ""),
    Triple("httpbin: status 404", "GET", "https://httpbin.org/status/404" to ""),
    Triple("httpbin: تأخير 2ث", "GET", "https://httpbin.org/delay/2" to ""),
    Triple("عنوان IP", "GET", "https://api.github.com/zen" to ""),
)

@Composable
fun ApiLabScreen() {
    var method by remember { mutableStateOf("GET") }
    var url by remember { mutableStateOf("https://jsonplaceholder.typicode.com/posts/1") }
    var headers by remember { mutableStateOf("Accept: application/json") }
    var authType by remember { mutableStateOf("None") }
    var token by remember { mutableStateOf("") }
    var user by remember { mutableStateOf("") }
    var pass by remember { mutableStateOf("") }
    var body by remember { mutableStateOf("") }
    var result by remember { mutableStateOf<ApiResult?>(null) }
    var sending by remember { mutableStateOf(false) }
    var tab by remember { mutableStateOf(0) }
    var showHistory by remember { mutableStateOf(false) }
    val scope = rememberCoroutineScope()
    val clip = LocalClipboardManager.current

    fun buildHeaders(): List<Pair<String, String>> {
        val h = Http.parseHeaders(headers).toMutableList()
        when (authType) {
            "Bearer" -> if (token.isNotBlank()) h += "Authorization" to "Bearer ${token.trim()}"
            "Basic" -> h += "Authorization" to "Basic " + Base64.encodeToString("$user:$pass".toByteArray(), Base64.NO_WRAP)
        }
        if (method in setOf("POST", "PUT", "PATCH") && body.isNotBlank() && h.none { it.first.equals("content-type", true) }) h += "Content-Type" to "application/json"
        return h
    }

    fun send() {
        if (url.isBlank() || sending) return
        sending = true
        scope.launch {
            val hs = buildHeaders()
            val r = Net.send(method, url, hs, body)
            result = r; tab = 0; sending = false
            Store.award("apilab")
            Store.addHistory(HistoryItem(System.currentTimeMillis(), method, Http.normalizeUrl(url), r.status, r.ms, headers, body, authType))
        }
    }

    if (showHistory) {
        Column(Modifier.fillMaxSize().padding(16.dp)) {
            Row(verticalAlignment = Alignment.CenterVertically) {
                Text("الطلبات السابقة", fontWeight = FontWeight.Bold, fontSize = 20.sp)
                Spacer(Modifier.weight(1f))
                Chip("مسح") { Store.clearHistory() }
                Spacer(Modifier.width(8.dp))
                Chip("رجوع") { showHistory = false }
            }
            if (Store.progress.history.isEmpty()) Text("لا توجد طلبات بعد.", Modifier.padding(top = 16.dp))
            LazyColumn(verticalArrangement = Arrangement.spacedBy(8.dp), modifier = Modifier.padding(top = 8.dp)) {
                items(Store.progress.history) { h ->
                    SoftCard(onClick = { method = h.method; url = h.url; headers = h.headers; body = h.body; authType = "None"; showHistory = false }) {
                        Row { Text(h.method, fontWeight = FontWeight.Bold, color = C.Violet); Spacer(Modifier.width(8.dp)); Text("${h.status} • ${h.ms}ms", color = if (h.status in 200..299) C.Green else C.Red, fontSize = 13.sp) }
                        Text(h.url, fontSize = 12.sp, fontFamily = Mono, maxLines = 2, style = TextStyle(textDirection = TextDirection.Ltr))
                    }
                }
            }
        }
        return
    }

    Column(Modifier.fillMaxSize().verticalScroll(rememberScrollState()).padding(16.dp), verticalArrangement = Arrangement.spacedBy(10.dp)) {
        Row(verticalAlignment = Alignment.CenterVertically) {
            Text("مختبر API 🔌", fontWeight = FontWeight.Bold, fontSize = 22.sp)
            Spacer(Modifier.weight(1f))
            Chip("السجل (${Store.progress.history.size})") { showHistory = true }
        }
        Text("أرسل طلبات HTTP حقيقية وشاهد الاستجابة كاملة.", color = MaterialTheme.colorScheme.onSurfaceVariant, fontSize = 13.sp)
        Row(Modifier.horizontalScroll(rememberScrollState()), horizontalArrangement = Arrangement.spacedBy(8.dp)) {
            API_EXAMPLES.forEach { (t, m, ub) -> Chip(t) { method = m; url = ub.first; body = ub.second; token = if (t.contains("Bearer")) "test-token" else token; authType = if (t.contains("Bearer")) "Bearer" else "None"; result = null } }
        }
        Row(Modifier.horizontalScroll(rememberScrollState()), horizontalArrangement = Arrangement.spacedBy(8.dp)) {
            METHODS.forEach { m -> Chip(m, selected = m == method) { method = m } }
        }
        OutlinedTextField(url, { url = it }, label = { Text("URL") }, modifier = Modifier.fillMaxWidth(), singleLine = true,
            textStyle = TextStyle(fontFamily = Mono, fontSize = 13.sp, textDirection = TextDirection.Ltr))
        OutlinedTextField(headers, { headers = it }, label = { Text("Headers (سطر لكل Header بصيغة Key: Value)") }, modifier = Modifier.fillMaxWidth(), minLines = 2, maxLines = 5,
            textStyle = TextStyle(fontFamily = Mono, fontSize = 13.sp, textDirection = TextDirection.Ltr))
        Row(Modifier.horizontalScroll(rememberScrollState()), horizontalArrangement = Arrangement.spacedBy(8.dp), verticalAlignment = Alignment.CenterVertically) {
            Text("Authorization:", fontSize = 13.sp)
            listOf("None", "Bearer", "Basic").forEach { a -> Chip(a, selected = a == authType) { authType = a } }
        }
        if (authType == "Bearer") OutlinedTextField(token, { token = it }, label = { Text("Bearer Token") }, modifier = Modifier.fillMaxWidth(), singleLine = true)
        if (authType == "Basic") Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
            OutlinedTextField(user, { user = it }, label = { Text("User") }, modifier = Modifier.weight(1f), singleLine = true)
            OutlinedTextField(pass, { pass = it }, label = { Text("Password") }, modifier = Modifier.weight(1f), singleLine = true)
        }
        if (method != "GET") OutlinedTextField(body, { body = it }, label = { Text("JSON Body") }, modifier = Modifier.fillMaxWidth(), minLines = 4, maxLines = 10,
            textStyle = TextStyle(fontFamily = Mono, fontSize = 13.sp, textDirection = TextDirection.Ltr))
        Row(horizontalArrangement = Arrangement.spacedBy(8.dp), verticalAlignment = Alignment.CenterVertically) {
            GradButton(if (sending) "جارٍ الإرسال…" else "إرسال Request", enabled = !sending) { send() }
            Chip("نسخ cURL") { clip.setText(AnnotatedString(Http.curl(method, Http.normalizeUrl(url), buildHeaders(), body))) }
            if (body.isNotBlank() && Http.isJson(body)) Chip("تنسيق JSON") { body = Http.prettyJson(body) }
        }
        result?.let { r ->
            SoftCard {
                if (!r.ok) {
                    Text("❌ ${r.error}", color = C.Red)
                } else {
                    val good = r.status in 200..299
                    Row(Modifier.horizontalScroll(rememberScrollState()), horizontalArrangement = Arrangement.spacedBy(14.dp), verticalAlignment = Alignment.CenterVertically) {
                        Text("${r.status} ${r.statusText}", fontWeight = FontWeight.Bold, color = if (good) C.Green else if (r.status in 300..399) C.Amber else C.Red)
                        Text("⏱ ${r.ms} ms", fontSize = 13.sp)
                        Text("📦 ${r.size} B", fontSize = 13.sp)
                    }
                    Spacer(Modifier.height(8.dp))
                    Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                        listOf("Body", "Headers (${r.headers.size})", "Raw").forEachIndexed { i, t -> Chip(t, selected = tab == i) { tab = i } }
                    }
                    Spacer(Modifier.height(8.dp))
                    val txt = when (tab) {
                        0 -> if (Http.isJson(r.body)) Http.prettyJson(r.body) else r.body
                        1 -> r.headers.joinToString("\n") { "${it.first}: ${it.second}" }
                        else -> r.body
                    }
                    if (tab == 0 && Http.isJson(r.body)) CodeBlock(txt.take(20000), "json")
                    else SelectionContainer { Text(txt.take(20000).ifBlank { "(فارغ)" }, fontFamily = Mono, fontSize = 12.sp, style = TextStyle(textDirection = TextDirection.Ltr),
                        modifier = Modifier.horizontalScroll(rememberScrollState())) }
                    Spacer(Modifier.height(8.dp))
                    Chip("نسخ النتيجة") { clip.setText(AnnotatedString(txt)) }
                }
            }
        }
    }
}
