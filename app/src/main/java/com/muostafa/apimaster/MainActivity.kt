package com.muostafa.apimaster

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.BackHandler
import androidx.activity.compose.setContent
import androidx.compose.foundation.layout.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalLayoutDirection
import androidx.compose.ui.unit.LayoutDirection
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.compose.ui.text.font.FontWeight
import com.chaquo.python.Python
import com.chaquo.python.android.AndroidPlatform
import kotlinx.coroutines.launch

data class Route(val kind: String, val arg: String = "", val replace: Boolean = false)

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        if (!Python.isStarted()) Python.start(AndroidPlatform(this))
        Store.init(this)
        setContent {
            CompositionLocalProviderRtl {
                AmaTheme(Store.darkMode) { Root() }
            }
        }
    }
}

@Composable
fun CompositionLocalProviderRtl(content: @Composable () -> Unit) {
    androidx.compose.runtime.CompositionLocalProvider(LocalLayoutDirection provides LayoutDirection.Rtl, content = content)
}

private val TABS = listOf(
    Triple("home", "الرئيسية", "🏠"), Triple("paths", "المنهج", "📚"), Triple("playground", "المحرر", "🐍"),
    Triple("apilab", "مختبر API", "🔌"), Triple("more", "المزيد", "☰"),
)

@Composable
fun Root() {
    var tab by remember { mutableStateOf("home") }
    var stack by remember { mutableStateOf(listOf<Route>()) }
    val scope = rememberCoroutineScope()
    val snack = remember { SnackbarHostState() }
    LaunchedEffect(Unit) {
        if (Store.serverUrl.isNotBlank()) {
            Backend.refreshContent()
            if (Store.loggedIn) Backend.sync()
        }
    }
    fun nav(r: Route) {
        stack = when {
            r.kind == "back" -> stack.dropLast(1)
            r.replace -> stack.dropLast(1) + r
            r.kind in setOf("projects", "achievements", "ai", "favorites", "daily", "settings") && r.arg.isEmpty() && false -> stack
            else -> stack + r
        }
    }
    BackHandler(enabled = stack.isNotEmpty() || tab != "home") { if (stack.isNotEmpty()) stack = stack.dropLast(1) else tab = "home" }
    Scaffold(
        containerColor = MaterialTheme.colorScheme.background,
        snackbarHost = { SnackbarHost(snack) },
        bottomBar = {
            if (stack.isEmpty()) NavigationBar(containerColor = MaterialTheme.colorScheme.surface) {
                TABS.forEach { (id, label, icon) ->
                    NavigationBarItem(selected = tab == id, onClick = { tab = id }, icon = { Text(icon, fontSize = 20.sp) }, label = { Text(label, fontSize = 11.sp) })
                }
            }
        },
    ) { pad ->
        Box(Modifier.padding(pad).fillMaxSize().statusBarsPadding()) {
            val top = stack.lastOrNull()
            if (top != null) {
                Column {
                    TextButton(onClick = { stack = stack.dropLast(1) }) { Text("→ رجوع") }
                    when (top.kind) {
                        "lesson" -> LessonScreen(top.arg, ::nav)
                        "quiz" -> QuizScreen(top.arg, ::nav)
                        "stage" -> StageScreen(top.arg, ::nav)
                        "project" -> ProjectScreen(top.arg, ::nav)
                        "projects" -> ProjectsScreen(::nav)
                        "achievements" -> AchievementsScreen()
                        "favorites" -> FavoritesScreen(::nav)
                        "daily" -> DailyScreen()
                        "ai" -> AiScreen(top.arg)
                        "settings" -> SettingsScreen()
                        "playground" -> PlaygroundScreen(top.arg)
                    }
                }
            } else when (tab) {
                "home" -> HomeScreen(::nav)
                "paths" -> PathsScreen(::nav)
                "playground" -> PlaygroundScreen()
                "apilab" -> ApiLabScreen()
                "more" -> MoreScreen(::nav)
            }
        }
    }
}

@Composable
fun MoreScreen(nav: (Route) -> Unit) {
    Column(Modifier.fillMaxSize().padding(16.dp), verticalArrangement = Arrangement.spacedBy(10.dp)) {
        Text("المزيد", fontWeight = FontWeight.Bold, fontSize = 22.sp)
        listOf("projects" to "🧩 Projects Lab — المشاريع العملية", "daily" to "⚡ تحدي اليوم", "achievements" to "🏆 الإنجازات والشهادات",
            "ai" to "🤖 المساعد الذكي", "favorites" to "⭐ المفضلة", "settings" to "⚙️ الإعدادات والحساب").forEach { (k, t) ->
            SoftCard(Modifier.fillMaxWidth(), onClick = { nav(Route(k)) }) { Text(t, fontWeight = FontWeight.SemiBold, fontSize = 16.sp) }
        }
    }
}
