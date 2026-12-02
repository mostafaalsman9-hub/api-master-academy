package com.muostafa.apimaster

import android.content.Context
import android.content.SharedPreferences
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.setValue
import java.io.File
import java.text.SimpleDateFormat
import java.util.Calendar
import java.util.Date
import java.util.Locale

/** Single source of truth: bundled content + remote content + progress + settings. */
object Store {
    private lateinit var ctx: Context
    private lateinit var prefs: SharedPreferences

    var content by mutableStateOf(Content())
        private set
    var progress by mutableStateOf(Progress())
        private set
    var darkMode by mutableStateOf(true)
    var serverUrl by mutableStateOf("")
    var aiKey by mutableStateOf("")
    var aiBase by mutableStateOf("https://api.groq.com/openai/v1")
    var aiModel by mutableStateOf("llama-3.3-70b-versatile")
    var accessToken by mutableStateOf("")
    var refreshToken by mutableStateOf("")
    var email by mutableStateOf("")
    var remoteVersion by mutableStateOf(0)
    var lastToast by mutableStateOf("")

    val loggedIn: Boolean get() = refreshToken.isNotEmpty()

    fun init(c: Context) {
        ctx = c.applicationContext
        prefs = ctx.getSharedPreferences("ama", Context.MODE_PRIVATE)
        darkMode = prefs.getBoolean("dark", true)
        serverUrl = prefs.getString("server", DEFAULT_SERVER) ?: DEFAULT_SERVER
        aiKey = prefs.getString("aiKey", "") ?: ""
        aiBase = prefs.getString("aiBase", aiBase) ?: aiBase
        aiModel = prefs.getString("aiModel", aiModel) ?: aiModel
        accessToken = prefs.getString("access", "") ?: ""
        refreshToken = prefs.getString("refresh", "") ?: ""
        email = prefs.getString("email", "") ?: ""
        remoteVersion = prefs.getInt("remoteVersion", 0)
        content = loadContent()
        progress = try {
            AppJson.decodeFromString(Progress.serializer(), File(ctx.filesDir, "progress.json").readText())
        } catch (e: Exception) { Progress() }
        progress = Rules.touchStreak(progress, day(0), day(-1)).also { save(it) }
    }

    const val DEFAULT_SERVER = ""   // set in Settings; empty means "offline mode"

    private fun loadContent(): Content {
        val remote = File(ctx.filesDir, "content_remote.json")
        if (remote.exists()) {
            try { return AppJson.decodeFromString(Content.serializer(), remote.readText()).also { if (it.lesson.isNotEmpty()) return it } } catch (_: Exception) {}
        }
        val txt = ctx.assets.open("content.json").bufferedReader().use { it.readText() }
        return AppJson.decodeFromString(Content.serializer(), txt)
    }

    fun applyRemote(json: String, version: Int) {
        val parsed = AppJson.decodeFromString(Content.serializer(), json)
        if (parsed.lesson.isEmpty()) return
        File(ctx.filesDir, "content_remote.json").writeText(json)
        prefs.edit().putInt("remoteVersion", version).apply()
        remoteVersion = version
        content = parsed
    }

    fun resetRemote() {
        File(ctx.filesDir, "content_remote.json").delete()
        prefs.edit().putInt("remoteVersion", 0).apply()
        remoteVersion = 0
        content = loadContent()
    }

    fun day(offset: Int): String {
        val cal = Calendar.getInstance(); cal.add(Calendar.DAY_OF_YEAR, offset)
        return SimpleDateFormat("yyyy-MM-dd", Locale.US).format(cal.time)
    }

    private fun save(p: Progress) {
        try { File(ctx.filesDir, "progress.json").writeText(AppJson.encodeToString(Progress.serializer(), p)) } catch (_: Exception) {}
    }

    fun update(f: (Progress) -> Progress) {
        var p = Rules.touchStreak(f(progress), day(0), day(-1))
        val b = Rules.badgesFor(p, content)
        if (b != p.badges) p = p.copy(badges = b)
        progress = p
        save(p)
    }

    fun replaceProgress(p: Progress) {
        val b = Rules.badgesFor(p, content)
        progress = p.copy(badges = b); save(progress)
    }

    fun award(badge: String) { if (badge !in progress.badges) update { it.copy(badges = it.badges + badge) } }

    fun lessonById(id: String): Lesson? = content.lesson.firstOrNull { it.id == id }
    fun lessonsOf(stage: String) = content.lesson.filter { it.stage == stage }
    fun nextLesson(): Lesson? {
        val last = progress.lastLesson
        val all = content.lesson
        val idx = all.indexOfFirst { it.id == last }
        return all.drop(idx + 1).firstOrNull { it.id !in progress.completedLessons }
            ?: all.firstOrNull { it.id !in progress.completedLessons }
    }

    fun completeLesson(id: String) {
        if (id in progress.completedLessons) { update { it.copy(lastLesson = id) }; return }
        update { it.copy(completedLessons = it.completedLessons + id, lastLesson = id, xp = it.xp + Rules.XP_LESSON) }
    }

    /** returns xp gained */
    fun submitQuiz(lessonId: String, correct: Int, total: Int): Int {
        val pct = if (total == 0) 0 else correct * 100 / total
        val prev = progress.quizScores[lessonId] ?: 0
        var gain = 0
        if (pct > prev) {
            val prevCorrect = if (total == 0) 0 else prev * total / 100
            gain = (correct - prevCorrect).coerceAtLeast(0) * Rules.XP_QUIZ_CORRECT
            if (pct == 100 && prev < 100) gain += Rules.XP_QUIZ_PERFECT
        }
        update {
            it.copy(
                quizScores = it.quizScores + (lessonId to maxOf(pct, prev)),
                passedQuizzes = if (pct >= 60) (it.passedQuizzes + lessonId).distinct() else it.passedQuizzes,
                xp = it.xp + gain,
            )
        }
        return gain
    }

    fun toggleFavorite(id: String) = update {
        it.copy(favorites = if (id in it.favorites) it.favorites - id else it.favorites + id)
    }

    fun markProject(id: String) {
        if (id in progress.doneProjects) return
        update { it.copy(doneProjects = it.doneProjects + id, xp = it.xp + Rules.XP_PROJECT) }
    }

    fun dailyChallenge(): Challenge? {
        val l = content.challenge
        return if (l.isEmpty()) null else l[Rules.dailyIndex(day(0), l.size)]
    }

    fun completeDaily(): Boolean {
        val d = day(0)
        if (d in progress.dailyDone) return false
        update { it.copy(dailyDone = it.dailyDone + d, xp = it.xp + Rules.XP_DAILY) }
        return true
    }

    fun addHistory(h: HistoryItem) = update { it.copy(history = (listOf(h) + it.history).take(100)) }
    fun clearHistory() = update { it.copy(history = emptyList()) }

    fun setName(n: String) = update { it.copy(name = n) }

    fun saveSettings() {
        prefs.edit().putBoolean("dark", darkMode).putString("server", serverUrl.trim().trimEnd('/'))
            .putString("aiKey", aiKey).putString("aiBase", aiBase).putString("aiModel", aiModel).apply()
    }

    fun saveSession(a: String, r: String, mail: String) {
        accessToken = a; refreshToken = r; email = mail
        prefs.edit().putString("access", a).putString("refresh", r).putString("email", mail).apply()
    }

    fun logout() = saveSession("", "", "")

    fun toast(s: String) { lastToast = s }
}
