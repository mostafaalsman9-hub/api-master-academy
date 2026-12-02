package com.muostafa.apimaster

import kotlinx.serialization.json.Json
import kotlinx.serialization.json.JsonElement
import kotlinx.serialization.json.JsonObject
import kotlinx.serialization.json.JsonArray
import kotlinx.serialization.json.JsonPrimitive
import kotlinx.serialization.json.buildJsonObject
import kotlinx.serialization.json.put

val AppJson = Json { ignoreUnknownKeys = true; encodeDefaults = true; isLenient = true; coerceInputValues = true }
val PrettyJson = Json { prettyPrint = true; prettyPrintIndent = "  " }

object Rules {
    const val XP_LESSON = 20
    const val XP_QUIZ_CORRECT = 10
    const val XP_QUIZ_PERFECT = 20
    const val XP_PROJECT = 100
    const val XP_DAILY = 30

    val levelTitles = listOf("مبتدئ", "متعلم", "مطوّر ناشئ", "مطوّر API", "مطوّر Backend", "مهندس Backend", "خبير", "أستاذ API")

    fun level(xp: Int): Int = (xp / 200) + 1
    fun levelTitle(xp: Int): String = levelTitles[minOf(level(xp) - 1, levelTitles.size - 1)]
    fun xpInLevel(xp: Int): Int = xp % 200

    /** Updates streak given today's date (yyyy-MM-dd) and yesterday's date. */
    fun touchStreak(p: Progress, today: String, yesterday: String): Progress = when (p.lastActive) {
        today -> p
        yesterday -> p.copy(streak = p.streak + 1, lastActive = today)
        else -> p.copy(streak = 1, lastActive = today)
    }

    fun overallPercent(p: Progress, totalLessons: Int): Int =
        if (totalLessons == 0) 0 else (p.completedLessons.distinct().size * 100) / totalLessons

    /** MCQ: option index. Free text: matches any accepted answer ignoring case/space. */
    fun grade(q: Quiz, choice: Int?, text: String?): Boolean =
        if (q.options.isNotEmpty()) choice == q.answer
        else {
            val norm = { s: String -> s.trim().lowercase().replace(Regex("\\s+"), " ") }
            q.text.split("|").any { norm(it) == norm(text ?: "") && it.isNotBlank() }
        }

    fun badgesFor(p: Progress, content: Content): List<String> {
        val b = p.badges.toMutableSet()
        if (p.completedLessons.isNotEmpty()) b += "first_lesson"
        if (p.completedLessons.size >= 10) b += "ten_lessons"
        if (p.doneProjects.isNotEmpty()) b += "first_project"
        if (p.streak >= 3) b += "streak3"
        if (p.streak >= 7) b += "streak7"
        if (p.xp >= 500) b += "xp500"
        if (p.xp >= 1500) b += "xp1500"
        if (p.quizScores.values.count { it >= 100 } >= 5) b += "quiz_master"
        if (p.dailyDone.size >= 3) b += "daily3"
        for (s in content.stage) {
            val ls = content.lesson.filter { it.stage == s.id }
            if (ls.isNotEmpty() && ls.all { it.id in p.completedLessons }) b += "stage_${s.id}"
        }
        return b.toList().sorted()
    }

    /** Deterministic daily challenge index so every device shows the same one per date. */
    fun dailyIndex(date: String, size: Int): Int =
        if (size == 0) 0 else Math.floorMod(date.hashCode(), size)

    fun stageDone(p: Progress, content: Content, stageId: String): Boolean {
        val ls = content.lesson.filter { it.stage == stageId }
        return ls.isNotEmpty() && ls.all { it.id in p.completedLessons }
    }
}

object Badges {
    val all: Map<String, Pair<String, String>> = mapOf(
        "first_lesson" to ("🌱" to "أول درس"),
        "ten_lessons" to ("📚" to "10 دروس"),
        "first_project" to ("🛠️" to "أول مشروع"),
        "streak3" to ("🔥" to "3 أيام متتالية"),
        "streak7" to ("⚡" to "أسبوع متواصل"),
        "xp500" to ("⭐" to "500 XP"),
        "xp1500" to ("🏆" to "1500 XP"),
        "quiz_master" to ("🎯" to "سيد الاختبارات"),
        "daily3" to ("📅" to "3 تحديات يومية"),
        "playground" to ("🐍" to "شغّلت كود Python"),
        "apilab" to ("🔌" to "أول طلب API"),
        "ai_chat" to ("🤖" to "تحدثت مع المساعد"),
    )
    fun label(id: String): Pair<String, String> = all[id] ?: when {
        id.startsWith("stage_") -> "🎓" to "إنهاء مرحلة ${id.removePrefix("stage_")}"
        else -> "🏅" to id
    }
}

object Http {
    /** "Key: Value" lines -> pairs (ignores blanks and comments). */
    fun parseHeaders(text: String): List<Pair<String, String>> =
        text.lines().map { it.trim() }.filter { it.isNotEmpty() && !it.startsWith("#") && it.contains(":") }
            .map { it.substringBefore(":").trim() to it.substringAfter(":").trim() }

    fun prettyJson(s: String): String = try {
        PrettyJson.encodeToString(JsonElement.serializer(), AppJson.parseToJsonElement(s))
    } catch (e: Exception) { s }

    fun isJson(s: String): Boolean = try { AppJson.parseToJsonElement(s); s.trim().let { it.startsWith("{") || it.startsWith("[") } } catch (e: Exception) { false }

    fun normalizeUrl(u: String): String {
        val t = u.trim()
        return if (t.startsWith("http://") || t.startsWith("https://")) t else "https://$t"
    }

    fun statusText(code: Int): String = when (code) {
        200 -> "OK"; 201 -> "Created"; 204 -> "No Content"; 301 -> "Moved Permanently"; 302 -> "Found"
        304 -> "Not Modified"; 400 -> "Bad Request"; 401 -> "Unauthorized"; 403 -> "Forbidden"
        404 -> "Not Found"; 405 -> "Method Not Allowed"; 409 -> "Conflict"; 422 -> "Unprocessable Entity"
        429 -> "Too Many Requests"; 500 -> "Internal Server Error"; 502 -> "Bad Gateway"; 503 -> "Service Unavailable"
        else -> ""
    }

    fun curl(method: String, url: String, headers: List<Pair<String, String>>, body: String): String {
        val sb = StringBuilder("curl -X $method '$url'")
        headers.forEach { sb.append(" \\\n  -H '${it.first}: ${it.second}'") }
        if (body.isNotBlank()) sb.append(" \\\n  -d '${body.replace("'", "'\\''")}'")
        return sb.toString()
    }
}

/** Tiny syntax tokenizer shared by the highlighter and its tests. */
object Highlight {
    enum class K { PLAIN, KEYWORD, STRING, COMMENT, NUMBER, FUNC }
    data class Span(val start: Int, val end: Int, val kind: K)

    private val kwPy = setOf("def","class","return","if","elif","else","for","while","in","import","from","as","try","except","finally","raise","with","lambda","pass","break","continue","None","True","False","and","or","not","is","async","await","yield","global","assert","del")
    private val kwKt = setOf("fun","val","var","class","object","interface","return","if","else","for","while","when","in","is","as","null","true","false","import","package","override","suspend","data","private","public","try","catch","finally","throw","const","companion","by","this")
    private val kwJs = setOf("function","const","let","var","return","if","else","for","while","in","of","import","from","export","class","new","null","undefined","true","false","async","await","try","catch","finally","throw","this","typeof","switch","case","break","default")
    private val kwSql = setOf("select","from","where","insert","into","values","update","set","delete","create","table","primary","key","foreign","references","join","left","inner","on","group","by","order","limit","and","or","not","null","integer","text","varchar","as","distinct","count","drop","alter","add","index","unique","default")
    private val kwSh = setOf("pip","python","python3","uvicorn","git","docker","cd","mkdir","curl","export","source","echo","sudo","apt","npm","install","run","build","pytest","alembic","touch","cat","ls","fastapi")

    fun keywords(lang: String): Set<String> = when (lang.lowercase()) {
        "python", "py", "" -> kwPy
        "kotlin", "kt", "java" -> kwKt
        "javascript", "js", "typescript", "ts", "dart", "html" -> kwJs
        "sql" -> kwSql
        "bash", "sh", "shell", "dockerfile" -> kwSh
        else -> emptySet()
    }

    fun tokenize(code: String, lang: String): List<Span> {
        val l = lang.lowercase()
        val kws = keywords(l)
        val sqlLike = l == "sql"
        val hashComment = l in setOf("python", "py", "bash", "sh", "shell", "dockerfile", "yaml", "yml", "")
        val slashComment = l in setOf("kotlin", "kt", "java", "javascript", "js", "typescript", "ts", "dart", "json", "html", "css")
        val spans = ArrayList<Span>()
        var i = 0
        val n = code.length
        while (i < n) {
            val c = code[i]
            when {
                (hashComment && c == '#') || (slashComment && c == '/' && i + 1 < n && code[i + 1] == '/') || (sqlLike && c == '-' && i + 1 < n && code[i + 1] == '-') -> {
                    val e = code.indexOf('\n', i).let { if (it < 0) n else it }
                    spans += Span(i, e, K.COMMENT); i = e
                }
                c == '"' || c == '\'' || c == '`' -> {
                    val triple = (c == '"' || c == '\'') && code.startsWith("$c$c$c", i)
                    var j = i + if (triple) 3 else 1
                    while (j < n) {
                        if (code[j] == '\\') { j += 2; continue }
                        if (triple && code.startsWith("$c$c$c", j)) { j += 3; break }
                        if (!triple && code[j] == c) { j++; break }
                        if (!triple && code[j] == '\n') break
                        j++
                    }
                    val e = minOf(j, n)
                    spans += Span(i, e, K.STRING); i = e
                }
                c.isDigit() -> {
                    var j = i
                    while (j < n && (code[j].isDigit() || code[j] == '.')) j++
                    spans += Span(i, j, K.NUMBER); i = j
                }
                c.isLetter() || c == '_' -> {
                    var j = i
                    while (j < n && (code[j].isLetterOrDigit() || code[j] == '_')) j++
                    val w = code.substring(i, j)
                    val key = if (sqlLike) w.lowercase() else w
                    when {
                        key in kws -> spans += Span(i, j, K.KEYWORD)
                        j < n && code[j] == '(' -> spans += Span(i, j, K.FUNC)
                    }
                    i = j
                }
                else -> i++
            }
        }
        return spans
    }
}

object Challenges {
    fun check(expect: String, out: String): Boolean = out.trim().replace("\r", "") == expect.trim()
}
