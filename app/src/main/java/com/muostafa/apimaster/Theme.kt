package com.muostafa.apimaster

import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.selection.SelectionContainer
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.LocalClipboardManager
import androidx.compose.ui.text.AnnotatedString
import androidx.compose.ui.text.SpanStyle
import androidx.compose.ui.text.buildAnnotatedString
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextDirection
import androidx.compose.ui.text.withStyle
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp

object C {
    val Blue = Color(0xFF2D6BFF)
    val Violet = Color(0xFF7C5CFF)
    val Green = Color(0xFF2ED18A)
    val Red = Color(0xFFFF5B7A)
    val Amber = Color(0xFFFFB84D)
    val grad = Brush.horizontalGradient(listOf(Blue, Violet))
}

private val Dark = darkColorScheme(
    primary = C.Violet, secondary = C.Blue, background = Color(0xFF0A0B14), surface = Color(0xFF141633),
    surfaceVariant = Color(0xFF1B1E45), onBackground = Color(0xFFE8EAFF), onSurface = Color(0xFFE8EAFF),
    onSurfaceVariant = Color(0xFF9AA0D0), outline = Color(0xFF2A2E5F), onPrimary = Color.White, error = C.Red,
)
private val Light = lightColorScheme(
    primary = Color(0xFF5B3FE0), secondary = C.Blue, background = Color(0xFFF4F5FF), surface = Color.White,
    surfaceVariant = Color(0xFFE9EBFF), onBackground = Color(0xFF14163A), onSurface = Color(0xFF14163A),
    onSurfaceVariant = Color(0xFF5A5F8F), outline = Color(0xFFCDD1F5), onPrimary = Color.White, error = Color(0xFFD62F52),
)

@Composable
fun AmaTheme(dark: Boolean, content: @Composable () -> Unit) {
    MaterialTheme(colorScheme = if (dark) Dark else Light, content = content)
}

@Composable
fun GradientCard(modifier: Modifier = Modifier, content: @Composable ColumnScope.() -> Unit) {
    Column(
        modifier.clip(RoundedCornerShape(20.dp)).background(Brush.linearGradient(listOf(Color(0xFF2D3CFF), Color(0xFF7C5CFF), Color(0xFF5B2DB5)))).padding(18.dp),
        content = content,
    )
}

@Composable
fun SoftCard(modifier: Modifier = Modifier, onClick: (() -> Unit)? = null, content: @Composable ColumnScope.() -> Unit) {
    val m = modifier.clip(RoundedCornerShape(16.dp)).let { if (onClick != null) it.clickable(onClick = onClick) else it }
    Column(
        m.background(MaterialTheme.colorScheme.surface).border(BorderStroke(1.dp, MaterialTheme.colorScheme.outline), RoundedCornerShape(16.dp)).padding(14.dp),
        content = content,
    )
}

@Composable
fun GradButton(text: String, modifier: Modifier = Modifier, enabled: Boolean = true, onClick: () -> Unit) {
    Box(
        modifier.clip(RoundedCornerShape(14.dp))
            .background(if (enabled) C.grad else Brush.horizontalGradient(listOf(Color(0xFF444866), Color(0xFF444866))))
            .clickable(enabled = enabled, onClick = onClick).padding(horizontal = 18.dp, vertical = 12.dp),
        contentAlignment = Alignment.Center,
    ) { Text(text, color = Color.White, fontWeight = FontWeight.Bold, fontSize = 15.sp) }
}

@Composable
fun Chip(text: String, selected: Boolean = false, onClick: () -> Unit) {
    val bg = if (selected) MaterialTheme.colorScheme.primary else MaterialTheme.colorScheme.surfaceVariant
    Text(text, color = if (selected) Color.White else MaterialTheme.colorScheme.onSurface, fontSize = 13.sp, fontWeight = FontWeight.SemiBold,
        modifier = Modifier.clip(RoundedCornerShape(50)).background(bg).clickable(onClick = onClick).padding(horizontal = 14.dp, vertical = 8.dp))
}

@Composable
fun ProgressBar(frac: Float, modifier: Modifier = Modifier) {
    Box(modifier.fillMaxWidth().height(8.dp).clip(RoundedCornerShape(50)).background(MaterialTheme.colorScheme.surfaceVariant)) {
        Box(Modifier.fillMaxWidth(frac.coerceIn(0f, 1f)).fillMaxHeight().background(C.grad))
    }
}

@Composable
fun SectionTitle(text: String, modifier: Modifier = Modifier) {
    Text(text, fontWeight = FontWeight.Bold, fontSize = 18.sp, modifier = modifier.padding(vertical = 8.dp))
}

val Mono = FontFamily.Monospace

fun highlight(code: String, lang: String): AnnotatedString {
    val spans = Highlight.tokenize(code, lang)
    return buildAnnotatedString {
        var pos = 0
        for (s in spans) {
            if (s.start > pos) append(code.substring(pos, s.start))
            val color = when (s.kind) {
                Highlight.K.KEYWORD -> Color(0xFFC792EA)
                Highlight.K.STRING -> Color(0xFFA5E075)
                Highlight.K.COMMENT -> Color(0xFF6C7396)
                Highlight.K.NUMBER -> Color(0xFFF78C6C)
                Highlight.K.FUNC -> Color(0xFF82AAFF)
                else -> Color.Unspecified
            }
            withStyle(SpanStyle(color = color)) { append(code.substring(s.start, s.end)) }
            pos = s.end
        }
        if (pos < code.length) append(code.substring(pos))
    }
}

@Composable
fun CodeBlock(code: String, lang: String, onRun: ((String) -> Unit)? = null) {
    val clip = LocalClipboardManager.current
    var copied by remember { mutableStateOf(false) }
    Column(Modifier.fillMaxWidth().clip(RoundedCornerShape(14.dp)).background(Color(0xFF0D0F26)).border(BorderStroke(1.dp, Color(0xFF2A2E5F)), RoundedCornerShape(14.dp))) {
        Row(Modifier.fillMaxWidth().background(Color(0xFF171A3D)).padding(horizontal = 12.dp, vertical = 6.dp), verticalAlignment = Alignment.CenterVertically) {
            Text(lang.ifBlank { "code" }, color = Color(0xFF9AA0D0), fontSize = 12.sp, fontFamily = Mono)
            Spacer(Modifier.weight(1f))
            if (onRun != null) {
                Text("▶ جرّب", color = C.Green, fontSize = 13.sp, fontWeight = FontWeight.Bold,
                    modifier = Modifier.clickable { onRun(code) }.padding(horizontal = 8.dp, vertical = 4.dp))
            }
            Text(if (copied) "✓ تم" else "نسخ", color = Color(0xFF9DB4FF), fontSize = 13.sp,
                modifier = Modifier.clickable { clip.setText(AnnotatedString(code)); copied = true }.padding(horizontal = 8.dp, vertical = 4.dp))
        }
        SelectionContainer {
            Text(highlight(code.trimEnd(), lang), fontFamily = Mono, fontSize = 13.sp, lineHeight = 19.sp, color = Color(0xFFE8EAFF),
                style = androidx.compose.ui.text.TextStyle(textDirection = TextDirection.Ltr),
                modifier = Modifier.horizontalScroll(rememberScrollState()).padding(12.dp))
        }
    }
}
