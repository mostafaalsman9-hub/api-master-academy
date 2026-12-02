package com.muostafa.apimaster

import android.content.Context
import android.content.Intent
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.input.PasswordVisualTransformation
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import kotlinx.coroutines.launch

@Composable
fun ProjectsScreen(nav: (Route) -> Unit) {
    Column(Modifier.fillMaxSize().verticalScroll(rememberScrollState()).padding(16.dp), verticalArrangement = Arrangement.spacedBy(10.dp)) {
        Text("Projects Lab 🧩", fontWeight = FontWeight.Bold, fontSize = 22.sp)
        Text("مشاريع كاملة بالأكواد وهيكل الملفات وخطوات التشغيل والاختبار.", color = MaterialTheme.colorScheme.onSurfaceVariant, fontSize = 13.sp)
        Store.content.project.forEachIndexed { i, p ->
            SoftCard(onClick = { nav(Route("project", p.id)) }) {
                Text("${p.icon} ${i + 1}. ${p.title}" + if (p.id in Store.progress.doneProjects) " ✅" else "", fontWeight = FontWeight.Bold)
                Text(p.idea, fontSize = 13.sp, color = MaterialTheme.colorScheme.onSurfaceVariant, maxLines = 2)
            }
        }
    }
}

@Composable
fun ProjectScreen(id: String, nav: (Route) -> Unit) {
    val p = Store.content.project.firstOrNull { it.id == id } ?: return
    Column(Modifier.fillMaxSize().verticalScroll(rememberScrollState()).padding(16.dp), verticalArrangement = Arrangement.spacedBy(10.dp)) {
        Text("${p.icon} ${p.title}", fontWeight = FontWeight.Bold, fontSize = 22.sp)
        SectionTitle("الفكرة"); Text(p.idea, lineHeight = 24.sp)
        if (p.requirements.isNotEmpty()) { SectionTitle("المتطلبات"); p.requirements.forEach { Text("• $it", lineHeight = 22.sp) } }
        if (p.tree.isNotBlank()) { SectionTitle("هيكل الملفات"); CodeBlock(p.tree, "") }
        p.files.forEach { f ->
            SectionTitle(f.path)
            if (f.explain.isNotBlank()) Text(f.explain, fontSize = 14.sp, color = MaterialTheme.colorScheme.onSurfaceVariant, lineHeight = 22.sp)
            CodeBlock(f.code, f.lang)
        }
        if (p.run.isNotEmpty()) { SectionTitle("خطوات التشغيل"); CodeBlock(p.run.joinToString("\n"), "bash") }
        if (p.tests.isNotEmpty()) { SectionTitle("الاختبار"); CodeBlock(p.tests.joinToString("\n"), "bash") }
        if (p.result.isNotBlank()) { SectionTitle("النتيجة النهائية"); Text(p.result, lineHeight = 24.sp) }
        val done = id in Store.progress.doneProjects
        Chip(if (done) "✓ أنجزت المشروع" else "أنجزت المشروع (+${Rules.XP_PROJECT} XP)", selected = done) { Store.markProject(id) }
        Spacer(Modifier.height(20.dp))
    }
}

@Composable
fun AchievementsScreen() {
    val p = Store.progress
    val ctx = LocalContext.current
    Column(Modifier.fillMaxSize().verticalScroll(rememberScrollState()).padding(16.dp), verticalArrangement = Arrangement.spacedBy(10.dp)) {
        Text("الإنجازات 🏆", fontWeight = FontWeight.Bold, fontSize = 22.sp)
        GradientCard(Modifier.fillMaxWidth()) {
            Text("${p.xp} XP", color = Color.White, fontWeight = FontWeight.Bold, fontSize = 30.sp)
            Text("المستوى ${Rules.level(p.xp)} • ${Rules.levelTitle(p.xp)}", color = Color(0xFFD8DAFF))
        }
        SectionTitle("الشارات")
        val earned = p.badges
        val allIds = (Badges.all.keys + Store.content.stage.map { "stage_${it.id}" }).toList()
        allIds.chunked(2).forEach { row ->
            Row(horizontalArrangement = Arrangement.spacedBy(10.dp)) {
                row.forEach { id ->
                    val (icon, label) = Badges.label(id)
                    val has = id in earned
                    SoftCard(Modifier.weight(1f)) {
                        Text(if (has) icon else "🔒", fontSize = 28.sp)
                        Text(if (id.startsWith("stage_")) "إنهاء: ${Store.content.stage.firstOrNull { it.id == id.removePrefix("stage_") }?.title ?: label}" else label,
                            fontSize = 13.sp, fontWeight = if (has) FontWeight.Bold else FontWeight.Normal,
                            color = if (has) MaterialTheme.colorScheme.onSurface else MaterialTheme.colorScheme.onSurfaceVariant)
                    }
                }
                if (row.size == 1) Spacer(Modifier.weight(1f))
            }
        }
        SectionTitle("الشهادات")
        val done = Store.content.stage.filter { Rules.stageDone(p, Store.content, it.id) }
        if (done.isEmpty()) Text("أنهِ جميع دروس مرحلة لتحصل على شهادتها.", color = MaterialTheme.colorScheme.onSurfaceVariant)
        done.forEach { s ->
            val name = p.name.ifBlank { "المتعلم" }
            GradientCard(Modifier.fillMaxWidth()) {
                Text("🎓 شهادة إتمام", color = Color.White, fontWeight = FontWeight.Bold, fontSize = 18.sp)
                Text("تشهد API MASTER ACADEMY بأن", color = Color(0xFFD8DAFF), fontSize = 13.sp)
                Text(name, color = Color.White, fontWeight = FontWeight.Bold, fontSize = 22.sp)
                Text("أتمّ بنجاح: ${s.title}", color = Color.White)
                Text(Store.day(0), color = Color(0xFFD8DAFF), fontSize = 12.sp)
                Spacer(Modifier.height(8.dp))
                Chip("مشاركة") { share(ctx, "🎓 حصلت على شهادة إتمام \"${s.title}\" من API MASTER ACADEMY — ${Rules.level(p.xp)} مستوى، ${p.xp} XP") }
            }
        }
    }
}

fun share(ctx: Context, text: String) {
    val i = Intent(Intent.ACTION_SEND).apply { type = "text/plain"; putExtra(Intent.EXTRA_TEXT, text) }
    ctx.startActivity(Intent.createChooser(i, "مشاركة").addFlags(Intent.FLAG_ACTIVITY_NEW_TASK))
}

@Composable
fun FavoritesScreen(nav: (Route) -> Unit) {
    val favs = Store.progress.favorites.mapNotNull { Store.lessonById(it) }
    Column(Modifier.fillMaxSize().verticalScroll(rememberScrollState()).padding(16.dp), verticalArrangement = Arrangement.spacedBy(10.dp)) {
        Text("المفضلة ⭐", fontWeight = FontWeight.Bold, fontSize = 22.sp)
        if (favs.isEmpty()) Text("اضغط النجمة داخل أي درس لإضافته هنا.")
        favs.forEach { l -> SoftCard(onClick = { nav(Route("lesson", l.id)) }) { Text(l.title, fontWeight = FontWeight.Bold); Text(l.summary, fontSize = 12.sp) } }
    }
}

@Composable
fun DailyScreen() {
    val ch = Store.dailyChallenge()
    if (ch == null) { Text("لا توجد تحديات.", Modifier.padding(16.dp)); return }
    var code by remember(ch.id) { mutableStateOf(ch.starter) }
    var result by remember { mutableStateOf<RunResult?>(null) }
    var verdict by remember { mutableStateOf("") }
    var running by remember { mutableStateOf(false) }
    var showHint by remember { mutableStateOf(false) }
    val scope = rememberCoroutineScope()
    val done = Store.day(0) in Store.progress.dailyDone
    Column(Modifier.fillMaxSize().verticalScroll(rememberScrollState()).padding(16.dp), verticalArrangement = Arrangement.spacedBy(10.dp)) {
        Text("⚡ تحدي اليوم" + if (done) " ✅" else "", fontWeight = FontWeight.Bold, fontSize = 22.sp)
        Text(ch.title, fontWeight = FontWeight.Bold, fontSize = 17.sp)
        Text(ch.prompt, lineHeight = 24.sp)
        CodeEditor(code, { code = it }, "python")
        Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
            GradButton(if (running) "…" else "▶ شغّل وتحقق", enabled = !running) {
                running = true
                scope.launch {
                    val r = PyRunner.run(code, "")
                    result = r; running = false
                    verdict = if (r.status == "ok" && Challenges.check(ch.expect, r.stdout)) {
                        if (Store.completeDaily()) "✅ صحيح! حصلت على +${Rules.XP_DAILY} XP" else "✅ صحيح! (أنجزت تحدي اليوم من قبل)"
                    } else if (r.status == "ok") "❌ المخرجات لا تطابق المطلوب. المطلوب بالضبط:\n${ch.expect}" else "❌ ${r.error.lines().lastOrNull() ?: "خطأ"}"
                }
            }
            if (ch.hint.isNotBlank()) Chip("تلميح") { showHint = !showHint }
        }
        if (showHint) Callout("💡", ch.hint, C.Green)
        if (verdict.isNotEmpty()) SoftCard { Text(verdict); result?.let { if (it.stdout.isNotEmpty()) Text("مخرجاتك:\n${it.stdout}", fontFamily = Mono, fontSize = 12.sp) } }
    }
}

@Composable
fun AiScreen(prefill: String = "") {
    val msgs = remember { mutableStateListOf<Pair<String, String>>() }
    var input by remember { mutableStateOf(prefill) }
    var busy by remember { mutableStateOf(false) }
    val scope = rememberCoroutineScope()
    val canDirect = Store.aiKey.isNotBlank()
    val canServer = Store.loggedIn && Store.serverUrl.isNotBlank()
    Column(Modifier.fillMaxSize().padding(16.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
        Text("المساعد الذكي 🤖", fontWeight = FontWeight.Bold, fontSize = 22.sp)
        if (!canDirect && !canServer) {
            Callout("🔑", "المساعد يحتاج أحد أمرين: (1) مفتاح API خاص بك من مزود مجاني مثل Groq أو OpenRouter أو Gemini — ضعه في الإعدادات وسيبقى على هاتفك فقط. (2) أو تسجيل الدخول إلى سيرفر الأكاديمية الذي يضبط له المدير مفتاح AI. لا يوجد رد وهمي.", C.Amber)
        }
        Column(Modifier.weight(1f).verticalScroll(rememberScrollState()), verticalArrangement = Arrangement.spacedBy(8.dp)) {
            if (msgs.isEmpty()) Text("اسأل عن أي كود أو خطأ أو مفهوم: «اشرح لي هذا الكود»، «ما معنى 422؟»، «اكتب لي Endpoint لتسجيل مستخدم».", color = MaterialTheme.colorScheme.onSurfaceVariant, fontSize = 13.sp)
            msgs.forEach { (r, t) ->
                SoftCard(Modifier.fillMaxWidth()) {
                    Text(if (r == "user") "أنت" else "المساعد", fontSize = 11.sp, color = C.Violet, fontWeight = FontWeight.Bold)
                    // render ``` blocks as code
                    val parts = t.split("```")
                    parts.forEachIndexed { pi, part ->
                        if (pi % 2 == 1) {
                            val lang = part.lineSequence().first().trim()
                            val code = if (part.contains('\n')) part.substringAfter('\n') else part
                            CodeBlock(code, lang)
                        } else if (part.isNotBlank()) androidx.compose.foundation.text.selection.SelectionContainer { Text(part.trim(), fontSize = 14.sp, lineHeight = 22.sp) }
                    }
                }
            }
            if (busy) Text("جارٍ التفكير…", color = MaterialTheme.colorScheme.onSurfaceVariant)
        }
        Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(8.dp)) {
            OutlinedTextField(input, { input = it }, modifier = Modifier.weight(1f), placeholder = { Text("اكتب سؤالك…") }, maxLines = 4)
            GradButton("إرسال", enabled = !busy && input.isNotBlank() && (canDirect || canServer)) {
                val q = input.trim(); input = ""; msgs.add("user" to q); busy = true
                scope.launch {
                    val hist = msgs.takeLast(12).toList()
                    val r = if (canDirect) Backend.aiDirect(hist) else Backend.aiViaServer(hist)
                    r.onSuccess { msgs.add("assistant" to it); Store.award("ai_chat") }
                        .onFailure { msgs.add("assistant" to "⚠️ " + when ((it as? Backend.Err)?.message) { "ai_not_configured" -> "السيرفر لم يضبط مفتاح الذكاء الاصطناعي بعد. أضف مفتاحك الخاص في الإعدادات."; else -> it.message ?: "خطأ" }) }
                    busy = false
                }
            }
        }
    }
}

@Composable
fun SettingsScreen() {
    val scope = rememberCoroutineScope()
    var status by remember { mutableStateOf("") }
    var mail by remember { mutableStateOf(Store.email) }
    var pw by remember { mutableStateOf("") }
    var name by remember { mutableStateOf(Store.progress.name) }
    var code by remember { mutableStateOf("") }
    var resetMode by remember { mutableStateOf(false) }
    var busy by remember { mutableStateOf(false) }
    fun errMsg(e: Throwable): String = when ((e as? Backend.Err)?.message) {
        "no_server" -> "أدخل عنوان السيرفر أولاً."
        "bad_credentials" -> "البريد أو كلمة المرور غير صحيحة."
        "email_taken" -> "هذا البريد مسجل مسبقاً."
        "rate_limited" -> "محاولات كثيرة، انتظر دقيقة."
        "account_disabled" -> "الحساب موقوف."
        "invalid_code" -> "الرمز غير صحيح أو منتهي."
        else -> e.message ?: "خطأ"
    }
    Column(Modifier.fillMaxSize().verticalScroll(rememberScrollState()).padding(16.dp), verticalArrangement = Arrangement.spacedBy(10.dp)) {
        Text("الإعدادات والحساب ⚙️", fontWeight = FontWeight.Bold, fontSize = 22.sp)
        SoftCard {
            Row(verticalAlignment = Alignment.CenterVertically) { Text("الوضع الداكن", Modifier.weight(1f)); Switch(Store.darkMode, { Store.darkMode = it; Store.saveSettings() }) }
        }
        SoftCard {
            Text("الملف الشخصي", fontWeight = FontWeight.Bold)
            OutlinedTextField(name, { name = it }, label = { Text("اسمك (يظهر في الشهادات)") }, modifier = Modifier.fillMaxWidth(), singleLine = true)
            Chip("حفظ الاسم") { Store.setName(name.trim()); if (Store.loggedIn) scope.launch { Backend.updateName(name.trim()) }; status = "تم حفظ الاسم" }
        }
        SoftCard {
            Text("سيرفر الأكاديمية (Backend)", fontWeight = FontWeight.Bold)
            Text("للحسابات والمزامنة وتحديث المحتوى من لوحة الإدارة. اتركه فارغاً للعمل بدون اتصال.", fontSize = 12.sp, color = MaterialTheme.colorScheme.onSurfaceVariant)
            OutlinedTextField(Store.serverUrl, { Store.serverUrl = it }, label = { Text("https://your-server.example") }, modifier = Modifier.fillMaxWidth(), singleLine = true)
            Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                Chip("حفظ + فحص الاتصال") { Store.saveSettings(); scope.launch { status = Backend.ping().fold({ "✅ السيرفر يعمل" }, { "❌ " + errMsg(it) }) } }
                Chip("تحديث المحتوى") { Store.saveSettings(); scope.launch { status = Backend.refreshContent().fold({ if (it) "✅ تم تحديث المحتوى" else "المحتوى محدّث" }, { "❌ " + errMsg(it) }) } }
            }
            if (Store.remoteVersion > 0) Chip("العودة للمحتوى المدمج") { Store.resetRemote(); status = "تم" }
        }
        SoftCard {
            if (Store.loggedIn) {
                Text("مسجّل الدخول: ${Store.email}", fontWeight = FontWeight.Bold)
                Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    Chip("مزامنة التقدم الآن") { scope.launch { status = Backend.sync().fold({ "✅ تمت المزامنة" }, { "❌ " + errMsg(it) }) } }
                    Chip("تسجيل الخروج") { scope.launch { Backend.logout(); status = "تم تسجيل الخروج" } }
                }
                Chip("حذف الحساب نهائياً") { scope.launch { status = Backend.deleteAccount().fold({ "تم حذف الحساب" }, { "❌ " + errMsg(it) }) } }
            } else {
                Text(if (resetMode) "استعادة كلمة المرور" else "تسجيل الدخول / إنشاء حساب", fontWeight = FontWeight.Bold)
                OutlinedTextField(mail, { mail = it }, label = { Text("البريد الإلكتروني") }, modifier = Modifier.fillMaxWidth(), singleLine = true)
                if (resetMode) OutlinedTextField(code, { code = it }, label = { Text("رمز الاستعادة (6 أرقام)") }, modifier = Modifier.fillMaxWidth(), singleLine = true)
                OutlinedTextField(pw, { pw = it }, label = { Text(if (resetMode) "كلمة المرور الجديدة (8+)" else "كلمة المرور (8+)") }, modifier = Modifier.fillMaxWidth(), singleLine = true, visualTransformation = PasswordVisualTransformation())
                Row(Modifier.horizontalScroll(rememberScrollState()), horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    if (!resetMode) {
                        GradButton(if (busy) "…" else "دخول", enabled = !busy) { busy = true; Store.saveSettings(); scope.launch { status = Backend.login(mail.trim(), pw).fold({ scope.launch { Backend.sync(); Backend.refreshContent() }; "✅ تم الدخول" }, { "❌ " + errMsg(it) }); busy = false } }
                        Chip("إنشاء حساب") { Store.saveSettings(); scope.launch { status = Backend.register(mail.trim(), pw, name.trim()).fold({ scope.launch { Backend.sync() }; "✅ تم إنشاء الحساب" }, { "❌ " + errMsg(it) }) } }
                        Chip("نسيت كلمة المرور") { resetMode = true }
                    } else {
                        Chip("طلب رمز") { Store.saveSettings(); scope.launch { status = Backend.forgot(mail.trim()).fold({ if (it == "email") "أرسلنا الرمز إلى بريدك" else "هذا السيرفر لا يرسل بريداً: اطلب الرمز من مدير الأكاديمية" }, { "❌ " + errMsg(it) }) } }
                        GradButton("تغيير كلمة المرور") { scope.launch { status = Backend.reset(mail.trim(), code.trim(), pw).fold({ resetMode = false; "✅ تم التغيير، سجّل الدخول" }, { "❌ " + errMsg(it) }) } }
                        Chip("رجوع") { resetMode = false }
                    }
                }
            }
        }
        SoftCard {
            Text("المساعد الذكي — مفتاحك الخاص (اختياري)", fontWeight = FontWeight.Bold)
            Text("يُحفظ على هاتفك فقط ولا يُرسل إلا لمزود الذكاء الاصطناعي الذي تحدده.", fontSize = 12.sp, color = MaterialTheme.colorScheme.onSurfaceVariant)
            OutlinedTextField(Store.aiBase, { Store.aiBase = it }, label = { Text("Base URL (متوافق مع OpenAI)") }, modifier = Modifier.fillMaxWidth(), singleLine = true)
            OutlinedTextField(Store.aiModel, { Store.aiModel = it }, label = { Text("اسم النموذج") }, modifier = Modifier.fillMaxWidth(), singleLine = true)
            OutlinedTextField(Store.aiKey, { Store.aiKey = it }, label = { Text("API Key") }, modifier = Modifier.fillMaxWidth(), singleLine = true, visualTransformation = PasswordVisualTransformation())
            Chip("حفظ") { Store.saveSettings(); status = "تم حفظ إعدادات الذكاء الاصطناعي" }
        }
        if (status.isNotEmpty()) Text(status, color = C.Amber, fontWeight = FontWeight.SemiBold)
        Spacer(Modifier.height(20.dp))
    }
}
