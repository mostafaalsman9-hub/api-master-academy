package com.muostafa.apimaster

import java.io.File
import org.junit.Assert.*
import org.junit.Test

class LogicTest {
    @Test fun levels() {
        assertEquals(1, Rules.level(0)); assertEquals(1, Rules.level(199)); assertEquals(2, Rules.level(200))
        assertEquals(Rules.levelTitles.last(), Rules.levelTitle(1_000_000))
        assertEquals(50, Rules.xpInLevel(250))
    }

    @Test fun streak() {
        val p = Progress(streak = 2, lastActive = "2026-01-01")
        assertEquals(3, Rules.touchStreak(p, "2026-01-02", "2026-01-01").streak)
        assertEquals(2, Rules.touchStreak(p, "2026-01-01", "2025-12-31").streak)
        assertEquals(1, Rules.touchStreak(p, "2026-01-09", "2026-01-08").streak)
    }

    @Test fun grading() {
        val mcq = Quiz("q", listOf("a", "b"), answer = 1)
        assertTrue(Rules.grade(mcq, 1, null)); assertFalse(Rules.grade(mcq, 0, null))
        val free = Quiz("q", text = "لا|no")
        assertTrue(Rules.grade(free, null, "  NO ")); assertFalse(Rules.grade(free, null, ""))
    }

    @Test fun percentAndDaily() {
        assertEquals(0, Rules.overallPercent(Progress(), 0))
        assertEquals(50, Rules.overallPercent(Progress(completedLessons = listOf("a", "a", "b")), 4))
        val i = Rules.dailyIndex("2026-05-05", 14)
        assertEquals(i, Rules.dailyIndex("2026-05-05", 14)); assertTrue(i in 0..13)
    }

    @Test fun http() {
        assertEquals("https://x.com", Http.normalizeUrl(" x.com "))
        assertEquals(listOf("A" to "1"), Http.parseHeaders("# c\nA: 1\nbad"))
        assertTrue(Http.isJson("{\"a\":1}")); assertFalse(Http.isJson("hello"))
        assertEquals("Not Found", Http.statusText(404))
        assertTrue(Http.curl("GET", "https://x", emptyList(), "").startsWith("curl -X GET"))
        assertTrue(Challenges.check("a b", "a b\n"))
    }

    @Test fun bundledContentIsConsistent() {
        val c = AppJson.decodeFromString(Content.serializer(), File("src/main/assets/content.json").readText())
        assertEquals(10, c.stage.size); assertEquals(10, c.project.size); assertTrue(c.challenge.size >= 14)
        val ids = c.lesson.map { it.id }; assertEquals(ids.size, ids.toSet().size)
        for (l in c.lesson) {
            assertTrue(l.id, c.stage.any { it.id == l.stage }); assertTrue(l.id, l.quiz.size >= 3)
            for (q in l.quiz) { if (q.options.isNotEmpty()) assertTrue(l.id, q.answer in q.options.indices) else assertTrue(q.text.isNotBlank()) }
        }
        for (s in c.stage) assertTrue(s.id, c.lesson.any { it.stage == s.id })
        for (p in c.project) assertTrue(p.id, p.files.isNotEmpty() && p.run.isNotEmpty())
    }
}
