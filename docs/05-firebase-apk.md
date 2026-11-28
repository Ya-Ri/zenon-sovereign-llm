# 05 — Firebase AI Logic or a single APK

Two app paths, both developer-friendly. Neither one boots the x86 bare-metal kernel on a phone — that kernel is x86-64 only.

## Path A — Firebase AI Logic (cloud fallback)

Firebase AI Logic (formerly Vertex AI in Firebase) lets an app call hosted Gemini models with a Firebase SDK, App Check, and optional Auth. Use it when you want an offline-first app with a managed cloud fallback.

1. Create a Firebase project, add an Android/iOS/Web app, download `google-services.json` (never commit it — see `.gitignore`).
2. Enable **Firebase AI Logic** and the desired Gemini model in the console.
3. Enable App Check and Auth rules; keep API keys client-side but restrict by App Check/package.
4. Add the SDK and call the model through the Firebase API. Example Kotlin sketch in [examples/firebase_snippet.kt](../examples/firebase_snippet.kt).
5. In vdesk, Firebase is **not** the default provider; remote `gpt-6-luna` stays default. Firebase is an optional app-side fallback only, with explicit approval and no paid tier.

```kotlin
// Pseudocode — see examples/firebase_snippet.kt
val ai = Firebase.ai(backend = GenerativeBackend.googleAI())
val model = ai.generativeModel("gemini-2.5-flash-lite")
val response = model.generateContent("Summarise this offline note")
```

## Path B — single offline APK (no Firebase)

Bundle a quantized model and an on-device runtime in one APK:

- Runtime: llama.cpp Android JNI, MLC LLM, or ExecuTorch.
- Model: Qwen3-0.6B Q8_0 / Q4_K_M in `assets/`, ~350–650 MiB depending on quantization.
- Gradle: `android:extractNativeLibs=true`, enable `android.bundle.enableUncompressedNativeLibs=false` for large assets if needed, use Asset Manager or copy to `filesDir` on first launch.
- No network permission required for pure offline mode. No secrets in the APK. Model files can be extracted from the APK by a determined user — design accordingly.
- Security workflows and AI-first apps can then run fully offline: prompts, local protocols, and tool calls stay on-device.

```text
APK
 ├─ lib/arm64-v8a/libllama.so
 ├─ assets/qwen3-0.6b-q8.gguf
 └─ Kotlin/Java UI → on-device inference → local tool/workflow layer
```

## Choosing

| Need | Path |
|---|---|
| Guaranteed offline, sovereign, no cloud | B — single APK |
| Offline-first with managed fallback | A — Firebase AI Logic |
| Fleet server-side inference | [03](03-vdesk-fleet-adaptation.md) + [04](04-dockerization.md) |
| GPU-class throughput | Separate GPU runtime, not the x86 kernel |

Practical rule: ship the interface first (OpenAI-compatible API), then let apps choose cloud or on-device. Do not chase benchmark headlines at the cost of developer usability.
