package com.muostafa.apimaster

import androidx.compose.animation.AnimatedVisibility
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp

@Composable
fun HomeScreen(nav: (Route) -> Unit) {
    val p = Store.progress
    val c = Store.content
    val pct = Rules.overallPercent(p, c.lesson.size)
    val next = Store.nextLesson()
    val last = Store.lessonById(p.lastLesson)
    val daily = Store.dailyChallenge()
    Column(Modifier.fillMaxSize().verticalScroll(rememberScrollState()).padding(16.dp), verticalArrangement = Arrangement.spacedBy(14.dp)) {
        GradientCard(Modifier.fillMaxWidth()) {
            Text("أهلاً ${p.name.ifBlank { "يا مبرمج" }} 👋", color = Color.White, fontWeight = FontWeight.Bold, fontSize = 22.sp)
            Text("المستوى ${Rules.level(p.xp)} • ${Rules.levelTitle(p.xp)}", color = Color(0xFFD8DAFF), fontSize = 14.sp)
            Spacer(Modifier.height(10.dp))
            ProgressBar(Rules.xpInLevel(p.xp) / 200f)
            Text("${p.xp} XP • ${200 - Rules.xpInLevel(p.xp)} XP للمستوى التالي", color = Color(0xFFD8DAFF), fontSize = 12.sp, modifier = Modifier.padding(top = 4.dp))
            Spacer(Modifier.height(12.dp))
            Row(horizontalArrangement = Arrangement.spacedBy(16.dp)) {
                Text("🔥 ${p.streak} يوم", color = Color.White, fontWeight = FontWeight.SemiBold)
                Text("📚 ${p.completedLessons.size}/${c.lesson.size} درس", color = Color.White, fontWeight = FontWeight.SemiBold)
                Text("🏅 ${p.badges.size}", color = Color.White, fontWeight = FontWeight.SemiBold)
            }
        }
        SoftCard {
            Text("نسبة تقدم التعلم: $pct%", fontWeight = FontWeight.Bold)
            Spacer(Modifier.height(8.dp)); ProgressBar(pct / 100f)
        }
        if (next != null) {
            SoftCard(onClick = { nav(Route("lesson", next.id)) }) {
                Text(if (last != null) "متابعة التعلم" else "ابدأ رحلتك", color = C.Violet, fontWeight = FontWeight.Bold, fontSize = 13.sp)
                if (last != null) Text("آخر درس: ${last.title}", fontSize = 12.sp, color = MaterialTheme.colorScheme.onSurfaceVariant)
                Text("▶ ${next.title}", fontWeight = FontWeight.Bold, fontSize = 17.sp, modifier = Modifier.padding(top = 4.dp))
                Text(next.summary, fontSize = 13.sp, color = MaterialTheme.colorScheme.onSurfaceVariant)
            }
        } else if (c.lesson.isNotEmpty()) {
            SoftCard { Text("🎉 أنهيت كل الدروس! جرّب المشاريع والتحديات اليومية.", fontWeight = FontWeight.Bold) }
        }
        val notices = c.notification + c.ad
        notices.take(2).forEach { n ->
            SoftCard { Text("📢 ${n.title}", fontWeight = FontWeight.Bold); if (n.body.isNotBlank()) Text(n.body, fontSize = 13.sp) }
        }
        if (daily != null) {
            val done = Store.day(0) in p.dailyDone
            SoftCard(onClick = { nav(Route("daily")) }) {
                Text("⚡ تحدي اليوم" + if (done) " ✅" else "", fontWeight = FontWeight.Bold)
                Text(daily.title, fontSize = 14.sp)
                Text("+${Rules.XP_DAILY} XP", color = C.Amber, fontSize = 12.sp)
            }
        }
        SectionTitle("مسارات التعلم")
        c.stage.forEach { s ->
            val ls = Store.lessonsOf(s.id)
            val done = ls.count { it.id in p.completedLessons }
            SoftCard(onClick = { nav(Route("stage", s.id)) }) {
                Row(verticalAlignment = Alignment.CenterVertically) {
                    Text(s.icon, fontSize = 28.sp)
                    Spacer(Modifier.width(12.dp))
                    Column(Modifier.weight(1f)) {
                        Text(s.title, fontWeight = FontWeight.Bold)
                        Text("$done / ${ls.size} دروس", fontSize = 12.sp, color = MaterialTheme.colorScheme.onSurfaceVariant)
                    }
                    if (Rules.stageDone(p, c, s.id)) Text("✅")
                }
                Spacer(Modifier.height(8.dp)); ProgressBar(if (ls.isEmpty()) 0f else done / ls.size.toFloat())
            }
        }
        SectionTitle("اختصارات")
        Row(Modifier.horizontalScroll(rememberScrollState()), horizontalArrangement = Arrangement.spacedBy(10.dp)) {
            Chip("🧩 المشاريع العملية") { nav(Route("projects")) }
            Chip("🏆 الإنجازات والشهادات") { nav(Route("achievements")) }
            Chip("🤖 المساعد") { nav(Route("ai")) }
            Chip("⭐ المفضلة") { nav(Route("favorites")) }
        }
        Spacer(Modifier.height(20.dp))
    }
}

@Composable
fun PathsScreen(nav: (Route) -> Unit) {
    val c = Store.content
    var q by remember { mutableStateOf("") }
    Column(Modifier.fillMaxSize().verticalScroll(rememberScrollState()).padding(16.dp), verticalArrangement = Arrangement.spacedBy(12.dp)) {
        Text("المنهج الكامل", fontWeight = FontWeight.Bold, fontSize = 22.sp)
        OutlinedTextField(q, { q = it }, label = { Text("ابحث في الدروس") }, modifier = Modifier.fillMaxWidth(), singleLine = true)
        if (q.isNotBlank()) {
            val r = c.lesson.filter { it.title.contains(q, true) || it.summary.contains(q, true) || it.blocks.any { b -> b.x.contains(q, true) } }
            if (r.isEmpty()) Text("لا نتائج.")
            r.forEach { l -> SoftCard(onClick = { nav(Route("lesson", l.id)) }) { Text(l.title, fontWeight = FontWeight.Bold); Text(l.summary, fontSize = 12.sp) } }
        } else {
            c.stage.forEachIndexed { i, s ->
                val ls = Store.lessonsOf(s.id)
                SoftCard(onClick = { nav(Route("stage", s.id)) }) {
                    Text("${s.icon}  المرحلة ${i + 1}: ${s.title}", fontWeight = FontWeight.Bold, fontSize = 16.sp)
                    Text(s.summary, fontSize = 13.sp, color = MaterialTheme.colorScheme.onSurfaceVariant)
                    Text("${ls.size} دروس • ${s.level}", fontSize = 12.sp, color = C.Violet, modifier = Modifier.padding(top = 4.dp))
                }
            }
        }
    }
}

@Composable
fun StageScreen(id: String, nav: (Route) -> Unit) {
    val s = Store.content.stage.firstOrNull { it.id == id } ?: return
    val ls = Store.lessonsOf(id)
    Column(Modifier.fillMaxSize().verticalScroll(rememberScrollState()).padding(16.dp), verticalArrangement = Arrangement.spacedBy(10.dp)) {
        Text("${s.icon} ${s.title}", fontWeight = FontWeight.Bold, fontSize = 22.sp)
        Text(s.summary, color = MaterialTheme.colorScheme.onSurfaceVariant)
        ls.forEachIndexed { i, l ->
            val done = l.id in Store.progress.completedLessons
            SoftCard(onClick = { nav(Route("lesson", l.id)) }) {
                Row(verticalAlignment = Alignment.CenterVertically) {
                    Box(Modifier.size(34.dp).clip(RoundedCornerShape(50)).background(if (done) C.Green else MaterialTheme.colorScheme.surfaceVariant), contentAlignment = Alignment.Center) {
                        Text(if (done) "✓" else "${i + 1}", color = if (done) Color.White else MaterialTheme.colorScheme.onSurface, fontWeight = FontWeight.Bold)
                    }
                    Spacer(Modifier.width(12.dp))
                    Column(Modifier.weight(1f)) {
                        Text(l.title, fontWeight = FontWeight.Bold)
                        Text("${l.minutes} دقائق • ${l.quiz.size} أسئلة" + (Store.progress.quizScores[l.id]?.let { " • أفضل نتيجة $it%" } ?: ""), fontSize = 12.sp, color = MaterialTheme.colorScheme.onSurfaceVariant)
                    }
                    if (l.id in Store.progress.favorites) Text("⭐")
                }
            }
        }
    }
}

@Composable
fun LessonScreen(id: String, nav: (Route) -> Unit) {
    val l = Store.lessonById(id)
    if (l == null) { Text("الدرس غير موجود", Modifier.padding(16.dp)); return }
    val fav = id in Store.progress.favorites
    LaunchedEffect(id) { Store.update { it.copy(lastLesson = id) } }
    val siblings = Store.content.lesson
    val idx = siblings.indexOfFirst { it.id == id }
    Column(Modifier.fillMaxSize().verticalScroll(rememberScrollState()).padding(16.dp), verticalArrangement = Arrangement.spacedBy(10.dp)) {
        Row(verticalAlignment = Alignment.CenterVertically) {
            Text(l.title, fontWeight = FontWeight.Bold, fontSize = 22.sp, modifier = Modifier.weight(1f))
            Text(if (fav) "⭐" else "☆", fontSize = 26.sp, modifier = Modifier.clickable { Store.toggleFavorite(id) }.padding(6.dp))
        }
        Text("⏱ ${l.minutes} دقائق", fontSize = 12.sp, color = MaterialTheme.colorScheme.onSurfaceVariant)
        l.blocks.forEach { b ->
            when (b.t) {
                "h" -> Text(b.x, fontWeight = FontWeight.Bold, fontSize = 18.sp, color = C.Violet, modifier = Modifier.padding(top = 8.dp))
                "p" -> Text(b.x, fontSize = 15.sp, lineHeight = 25.sp)
                "code" -> CodeBlock(b.x, b.lang, if (b.run && (b.lang == "python" || b.lang == "py")) ({ code -> nav(Route("playground", code)) }) else null)
                "tip" -> Callout("💡", b.x, C.Green)
                "warn" -> Callout("⚠️", b.x, C.Amber)
                "note" -> Callout("📌", b.x, C.Blue)
                "list" -> Column(verticalArrangement = Arrangement.spacedBy(4.dp)) { b.items.forEach { Text("• $it", fontSize = 15.sp, lineHeight = 23.sp) } }
                "table" -> TableBlock(b.rows)
            }
        }
        Spacer(Modifier.height(8.dp))
        if (l.quiz.isNotEmpty()) GradButton("📝 اختبار الدرس (${l.quiz.size} أسئلة)", Modifier.fillMaxWidth()) { nav(Route("quiz", l.id)) }
        val done = id in Store.progress.completedLessons
        Chip(if (done) "✓ تم إكمال الدرس" else "تمّ — أكملت الدرس (+${Rules.XP_LESSON} XP)", selected = done) { Store.completeLesson(id) }
        Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
            if (idx > 0) Chip("→ السابق") { nav(Route("lesson", siblings[idx - 1].id, replace = true)) }
            if (idx >= 0 && idx < siblings.size - 1) Chip("التالي ←") { nav(Route("lesson", siblings[idx + 1].id, replace = true)) }
            Chip("🤖 اسأل المساعد") { nav(Route("ai", "اشرح لي درس: ${l.title}")) }
        }
        Spacer(Modifier.height(24.dp))
    }
}

@Composable
fun Callout(icon: String, text: String, color: Color) {
    Row(Modifier.fillMaxWidth().clip(RoundedCornerShape(12.dp)).background(color.copy(alpha = 0.14f)).padding(12.dp)) {
        Text(icon, fontSize = 18.sp); Spacer(Modifier.width(8.dp)); Text(text, fontSize = 14.sp, lineHeight = 22.sp)
    }
}

@Composable
fun TableBlock(rows: List<List<String>>) {
    if (rows.isEmpty()) return
    Column(Modifier.fillMaxWidth().clip(RoundedCornerShape(12.dp)).background(MaterialTheme.colorScheme.surface)) {
        rows.forEachIndexed { i, r ->
            Row(Modifier.fillMaxWidth().background(if (i == 0) MaterialTheme.colorScheme.surfaceVariant else Color.Transparent).padding(10.dp)) {
                r.forEach { cell -> Text(cell, Modifier.weight(1f), fontSize = 13.sp, fontWeight = if (i == 0) FontWeight.Bold else FontWeight.Normal) }
            }
        }
    }
}

@Composable
fun QuizScreen(lessonId: String, nav: (Route) -> Unit) {
    val l = Store.lessonById(lessonId) ?: return
    QuizRunner(title = "اختبار: ${l.title}", questions = l.quiz, onFinish = { correct, total -> Store.submitQuiz(lessonId, correct, total) },
        footer = { Chip("رجوع للدرس") { nav(Route("back")) } })
}

@Composable
fun QuizRunner(title: String, questions: List<Quiz>, onFinish: (Int, Int) -> Int, footer: @Composable () -> Unit) {
    var i by remember { mutableStateOf(0) }
    var choice by remember { mutableStateOf<Int?>(null) }
    var text by remember { mutableStateOf("") }
    var checked by remember { mutableStateOf(false) }
    var correct by remember { mutableStateOf(0) }
    var finished by remember { mutableStateOf(false) }
    var gained by remember { mutableStateOf(0) }
    Column(Modifier.fillMaxSize().verticalScroll(rememberScrollState()).padding(16.dp), verticalArrangement = Arrangement.spacedBy(12.dp)) {
        Text(title, fontWeight = FontWeight.Bold, fontSize = 20.sp)
        if (questions.isEmpty()) { Text("لا توجد أسئلة."); footer(); return@Column }
        if (finished) {
            val pct = correct * 100 / questions.size
            GradientCard(Modifier.fillMaxWidth()) {
                Text(if (pct >= 60) "🎉 أحسنت!" else "حاول مرة أخرى 💪", color = Color.White, fontWeight = FontWeight.Bold, fontSize = 24.sp)
                Text("النتيجة: $correct / ${questions.size} ($pct%)", color = Color.White)
                if (gained > 0) Text("+$gained XP", color = Color(0xFFFFE08A), fontWeight = FontWeight.Bold)
            }
            GradButton("إعادة الاختبار") { i = 0; choice = null; text = ""; checked = false; correct = 0; finished = false; gained = 0 }
            footer()
            return@Column
        }
        val q = questions[i]
        ProgressBar((i) / questions.size.toFloat())
        Text("سؤال ${i + 1} من ${questions.size}", fontSize = 12.sp, color = MaterialTheme.colorScheme.onSurfaceVariant)
        Text(q.q, fontWeight = FontWeight.Bold, fontSize = 17.sp, lineHeight = 26.sp)
        if (q.code.isNotBlank()) CodeBlock(q.code, "python")
        if (q.options.isNotEmpty()) {
            q.options.forEachIndexed { oi, o ->
                val bg = when {
                    checked && oi == q.answer -> C.Green.copy(alpha = 0.25f)
                    checked && oi == choice -> C.Red.copy(alpha = 0.25f)
                    oi == choice -> C.Violet.copy(alpha = 0.25f)
                    else -> MaterialTheme.colorScheme.surface
                }
                Text(o, Modifier.fillMaxWidth().clip(RoundedCornerShape(12.dp)).background(bg).clickable(enabled = !checked) { choice = oi }.padding(14.dp), fontSize = 15.sp)
            }
        } else {
            OutlinedTextField(text, { text = it }, label = { Text("إجابتك") }, enabled = !checked, modifier = Modifier.fillMaxWidth(), singleLine = true)
        }
        if (!checked) {
            GradButton("تحقق", enabled = (q.options.isNotEmpty() && choice != null) || (q.options.isEmpty() && text.isNotBlank())) {
                checked = true
                if (Rules.grade(q, choice, text)) correct++
            }
        } else {
            val ok = Rules.grade(q, choice, text)
            Callout(if (ok) "✅" else "❌", (if (ok) "إجابة صحيحة. " else "إجابة خاطئة. " + (if (q.options.isEmpty()) "الصحيح: ${q.text.substringBefore("|")}. " else "")) + q.why, if (ok) C.Green else C.Red)
            GradButton(if (i == questions.size - 1) "إنهاء" else "التالي") {
                if (i == questions.size - 1) { gained = onFinish(correct, questions.size); finished = true }
                else { i++; choice = null; text = ""; checked = false }
            }
        }
    }
}
