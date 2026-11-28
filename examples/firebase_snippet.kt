// Optional Firebase AI Logic path — cloud fallback, not an offline replacement.
// Add Firebase to the Android app, enable Firebase AI Logic, restrict with App Check.
// Never commit google-services.json (see .gitignore).

import com.google.firebase.Firebase
import com.google.firebase.ai.ai
import com.google.firebase.ai.type.GenerativeBackend
import com.google.firebase.ai.type.content

suspend fun askCloudFallback(prompt: String): String {
    val model = Firebase.ai(backend = GenerativeBackend.googleAI())
        .generativeModel("gemini-2.5-flash-lite") // choose an allowed model in Firebase console
    val response = model.generateContent(content { text(prompt) })
    return response.text ?: ""
}

// Offline APK path instead: use llama.cpp JNI / MLC / ExecuTorch with a bundled
// Qwen3-0.6B GGUF in assets/. No network permission, no Firebase dependency.
