package com.muostafa.apimaster

import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import kotlinx.serialization.json.*
import okhttp3.Headers.Companion.toHeaders
import okhttp3.MediaType.Companion.toMediaTypeOrNull
import okhttp3.OkHttpClient
import okhttp3.Request
import okhttp3.RequestBody.Companion.toRequestBody
import java.util.concurrent.TimeUnit

data class ApiResult(
    val ok: Boolean,
    val status: Int = 0,
    val statusText: String = "",
    val ms: Long = 0,
    val headers: List<Pair<String, String>> = emptyList(),
    val body: String = "",
    val size: Int = 0,
    val error: String = "",
)

object Net {
    val client: OkHttpClient = OkHttpClient.Builder()
        .connectTimeout(15, TimeUnit.SECONDS).readTimeout(30, TimeUnit.SECONDS).writeTimeout(30, TimeUnit.SECONDS)
        .followRedirects(true).build()

    /** Real HTTP request used by API Lab. */
    suspend fun send(
        method: String, url: String, headers: List<Pair<String, String>>, body: String,
    ): ApiResult = withContext(Dispatchers.IO) {
        try {
            val b = Request.Builder().url(Http.normalizeUrl(url))
            headers.forEach { (k, v) -> try { b.addHeader(k, v) } catch (_: Exception) {} }
            val needsBody = method in setOf("POST", "PUT", "PATCH")
            val ct = headers.firstOrNull { it.first.equals("content-type", true) }?.second ?: "application/json"
            val rb = if (needsBody) body.toRequestBody(ct.toMediaTypeOrNull()) else if (method == "DELETE" && body.isNotBlank()) body.toRequestBody(ct.toMediaTypeOrNull()) else null
            b.method(method, rb)
            val t0 = System.nanoTime()
            client.newCall(b.build()).execute().use { r ->
                val text = r.body?.string() ?: ""
                val ms = (System.nanoTime() - t0) / 1_000_000
                ApiResult(true, r.code, r.message.ifBlank { Http.statusText(r.code) }, ms,
                    r.headers.names().flatMap { n -> r.headers.values(n).map { n to it } }, text, text.toByteArray().size)
            }
        } catch (e: IllegalArgumentException) {
            ApiResult(false, error = "رابط غير صالح: ${e.message}")
        } catch (e: Exception) {
            ApiResult(false, error = "تعذر الاتصال: ${e.javaClass.simpleName} ${e.message ?: ""}")
        }
    }
}

/** Backend client (accounts, sync, remote content, AI proxy). */
object Backend {
    class Err(val code: Int, msg: String) : Exception(msg)

    private val JSON = "application/json".toMediaTypeOrNull()

    private fun base(): String {
        val s = Store.serverUrl.trim().trimEnd('/')
        if (s.isEmpty()) throw Err(0, "no_server")
        return Http.normalizeUrl(s)
    }

    private fun errText(code: Int, body: String): String {
        val d = try { AppJson.parseToJsonElement(body).jsonObject["detail"]?.let { if (it is JsonPrimitive) it.content else it.toString() } } catch (_: Exception) { null }
        return d ?: "HTTP $code"
    }

    private fun call(method: String, path: String, json: String? = null, auth: Boolean = false, retry: Boolean = true): String {
        val b = Request.Builder().url(base() + path)
        if (auth && Store.accessToken.isNotEmpty()) b.addHeader("Authorization", "Bearer ${Store.accessToken}")
        b.method(method, json?.toRequestBody(JSON) ?: if (method == "GET") null else "".toRequestBody(JSON))
        Net.client.newCall(b.build()).execute().use { r ->
            val text = r.body?.string() ?: ""
            if (r.code == 401 && auth && retry && Store.refreshToken.isNotEmpty() && refresh()) return call(method, path, json, auth, false)
            if (!r.isSuccessful) throw Err(r.code, errText(r.code, text))
            return text
        }
    }

    private fun refresh(): Boolean = try {
        val body = buildJsonObject { put("refresh_token", Store.refreshToken) }.toString()
        val b = Request.Builder().url(base() + "/auth/refresh").post(body.toRequestBody(JSON)).build()
        Net.client.newCall(b).execute().use { r ->
            if (!r.isSuccessful) { Store.logout(); false }
            else {
                val o = AppJson.parseToJsonElement(r.body!!.string()).jsonObject
                Store.saveSession(o["access_token"]!!.jsonPrimitive.content, o["refresh_token"]!!.jsonPrimitive.content, Store.email); true
            }
        }
    } catch (e: Exception) { false }

    private suspend fun <T> io(f: () -> T): Result<T> = withContext(Dispatchers.IO) {
        try { Result.success(f()) } catch (e: Err) { Result.failure(e) }
        catch (e: Exception) { Result.failure(Err(-1, "تعذر الاتصال بالسيرفر (${e.javaClass.simpleName})")) }
    }

    suspend fun register(email: String, pw: String, name: String) = io {
        val j = buildJsonObject { put("email", email); put("password", pw); put("name", name) }.toString()
        storeTokens(call("POST", "/auth/register", j), email)
    }

    suspend fun login(email: String, pw: String) = io {
        val j = buildJsonObject { put("email", email); put("password", pw); put("device", "android") }.toString()
        storeTokens(call("POST", "/auth/login", j), email)
    }

    private fun storeTokens(text: String, email: String) {
        val o = AppJson.parseToJsonElement(text).jsonObject
        Store.saveSession(o["access_token"]!!.jsonPrimitive.content, o["refresh_token"]!!.jsonPrimitive.content, email)
    }

    suspend fun forgot(email: String) = io {
        val j = buildJsonObject { put("email", email) }.toString()
        AppJson.parseToJsonElement(call("POST", "/auth/forgot", j)).jsonObject["delivery"]?.jsonPrimitive?.content ?: "admin"
    }

    suspend fun reset(email: String, code: String, pw: String) = io {
        val j = buildJsonObject { put("email", email); put("code", code); put("new_password", pw) }.toString()
        call("POST", "/auth/reset", j); true
    }

    suspend fun logout() = io {
        val j = buildJsonObject { put("refresh_token", Store.refreshToken) }.toString()
        try { call("POST", "/auth/logout", j) } catch (_: Exception) {}
        Store.logout()
    }

    suspend fun updateName(name: String) = io {
        call("PATCH", "/me", buildJsonObject { put("name", name) }.toString(), auth = true); true
    }

    suspend fun deleteAccount() = io { call("DELETE", "/me", auth = true); Store.logout(); true }

    /** Push local progress and pull merged result. */
    suspend fun sync() = io {
        val local = AppJson.encodeToString(Progress.serializer(), Store.progress)
        val merged = call("PUT", "/sync", local, auth = true)
        val p = AppJson.decodeFromString(Progress.serializer(), merged)
        Store.replaceProgress(p.copy(name = Store.progress.name.ifBlank { p.name }, lastActive = Store.progress.lastActive))
        true
    }

    /** Download admin-managed content when the server version is newer. Returns true when updated. */
    suspend fun refreshContent() = io {
        val v = AppJson.parseToJsonElement(call("GET", "/content/version")).jsonObject["version"]!!.jsonPrimitive.int
        if (v == Store.remoteVersion) false
        else {
            val o = AppJson.parseToJsonElement(call("GET", "/content")).jsonObject["content"]!!.jsonObject
            Store.applyRemote(o.toString(), v); true
        }
    }

    suspend fun ping() = io { call("GET", "/health"); true }

    suspend fun aiStatus() = io {
        AppJson.parseToJsonElement(call("GET", "/ai/status")).jsonObject["configured"]!!.jsonPrimitive.boolean
    }

    suspend fun aiViaServer(history: List<Pair<String, String>>) = io {
        val arr = JsonArray(history.map { buildJsonObject { put("role", it.first); put("content", it.second) } })
        val j = buildJsonObject { put("messages", arr) }.toString()
        AppJson.parseToJsonElement(call("POST", "/ai/chat", j, auth = true)).jsonObject["reply"]!!.jsonPrimitive.content
    }

    /** Bring-your-own-key: direct call to an OpenAI-compatible endpoint (key stays on the device). */
    suspend fun aiDirect(history: List<Pair<String, String>>) = io {
        val sys = "أنت مساعد برمجي عربي متخصص في تعليم API وBackend وPython وFastAPI وقواعد البيانات. اشرح خطوة بخطوة بالعربية مع إبقاء المصطلحات الإنجليزية وشرحها، واكتب الأكواد في كتل واضحة."
        val msgs = JsonArray(listOf(buildJsonObject { put("role", "system"); put("content", sys) }) +
            history.map { buildJsonObject { put("role", it.first); put("content", it.second) } })
        val j = buildJsonObject { put("model", Store.aiModel); put("messages", msgs); put("temperature", 0.3); put("max_tokens", 1500) }.toString()
        val rq = Request.Builder().url(Store.aiBase.trimEnd('/') + "/chat/completions")
            .addHeader("Authorization", "Bearer ${Store.aiKey}").post(j.toRequestBody(JSON)).build()
        Net.client.newCall(rq).execute().use { r ->
            val t = r.body?.string() ?: ""
            if (!r.isSuccessful) throw Err(r.code, "مزود الذكاء الاصطناعي رد بخطأ ${r.code}: " + t.take(200))
            AppJson.parseToJsonElement(t).jsonObject["choices"]!!.jsonArray[0].jsonObject["message"]!!.jsonObject["content"]!!.jsonPrimitive.content
        }
    }
}
