package com.muostafa.apimaster

import kotlinx.serialization.Serializable

@Serializable
data class Block(
    val t: String,                 // p | h | code | tip | warn | list | table | note
    val x: String = "",
    val lang: String = "",
    val run: Boolean = false,
    val items: List<String> = emptyList(),
    val rows: List<List<String>> = emptyList(),
)

@Serializable
data class Quiz(
    val q: String,
    val options: List<String> = emptyList(),   // empty => free-text answer
    val answer: Int = 0,                       // index for MCQ
    val text: String = "",                     // accepted answer(s) separated by | for free-text
    val why: String = "",
    val code: String = "",
)

@Serializable
data class Lesson(
    val id: String,
    val stage: String = "",
    val title: String,
    val summary: String = "",
    val minutes: Int = 8,
    val blocks: List<Block> = emptyList(),
    val quiz: List<Quiz> = emptyList(),
)

@Serializable
data class Stage(
    val id: String,
    val title: String,
    val icon: String = "📘",
    val summary: String = "",
    val level: String = "",
)

@Serializable
data class ProjectFile(val path: String, val explain: String = "", val code: String = "", val lang: String = "python")

@Serializable
data class Project(
    val id: String,
    val title: String,
    val icon: String = "🧩",
    val idea: String = "",
    val requirements: List<String> = emptyList(),
    val tree: String = "",
    val files: List<ProjectFile> = emptyList(),
    val run: List<String> = emptyList(),
    val tests: List<String> = emptyList(),
    val result: String = "",
)

@Serializable
data class Challenge(
    val id: String,
    val title: String,
    val prompt: String,
    val starter: String = "",
    val expect: String = "",          // exact expected stdout (trimmed)
    val hint: String = "",
)

@Serializable
data class Notice(val id: String = "", val title: String = "", val body: String = "", val url: String = "", val ts: Long = 0)

@Serializable
data class Content(
    val stage: List<Stage> = emptyList(),
    val lesson: List<Lesson> = emptyList(),
    val project: List<Project> = emptyList(),
    val challenge: List<Challenge> = emptyList(),
    val question: List<Quiz> = emptyList(),
    val notification: List<Notice> = emptyList(),
    val ad: List<Notice> = emptyList(),
)

@Serializable
data class HistoryItem(
    val t: Long,
    val method: String,
    val url: String,
    val status: Int = 0,
    val ms: Long = 0,
    val headers: String = "",
    val body: String = "",
    val auth: String = "",
)

@Serializable
data class Progress(
    val xp: Int = 0,
    val streak: Int = 0,
    val lastActive: String = "",
    val lastLesson: String = "",
    val completedLessons: List<String> = emptyList(),
    val passedQuizzes: List<String> = emptyList(),
    val quizScores: Map<String, Int> = emptyMap(),
    val doneProjects: List<String> = emptyList(),
    val dailyDone: List<String> = emptyList(),
    val badges: List<String> = emptyList(),
    val favorites: List<String> = emptyList(),
    val history: List<HistoryItem> = emptyList(),
    val name: String = "",
)
