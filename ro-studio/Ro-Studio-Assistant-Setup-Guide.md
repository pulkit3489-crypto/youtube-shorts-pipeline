# **Ro-Studio Assistant Setup Guide (Step-by-Step)**

---

This guide explains **exact, simple values** to enter inside **Ro-Studio → Assistant → Settings** on your Android phone, including API Key, Custom Endpoint, Direct Model, Model ID, and Available Models.

**Important: Can you add Antigravity here?**

No. **Antigravity does not have an API key, plugin, or Custom OpenAI-compatible URL.** Instead, use **Google (Gemini)** directly inside Ro-Studio (free tier available) — it uses the same Gemini model family.

## **Option 1 (Easiest & Recommended): Use Google Gemini Directly**

You do **not** need Custom OpenAI-compatible for this option.

> 1. Open your phone browser and go to **Google AI Studio**: https\://aistudio.google.com/apikey  
> 2. Sign in with your Google account.  
> 3. Tap **Create API key** and copy the key (it starts with AIza...).  
> 4. Open **Ro-Studio** on your phone → open a Baseplate → tap the purple **Assistant** icon (top right).  
> 5. Open **Settings** inside the Assistant panel.  
> 6. Under **Provider**, select **Google**.  
> 7. Paste your copied key into the **API Key** box.  
> 8. Save settings, then pick a model from **Available Models** (for example, **Gemini 2.5 Flash** or **Gemini 3.5 Flash** if shown in your list).

## **Option 2: Custom OpenAI-Compatible Provider**

Use this only if you want to connect a third-party service (like **OpenRouter**, **Groq**, or **Google Gemini’s OpenAI-compatible endpoint**). Leave **API Key** blank only for local servers running on your own network.

| Field in Ro-Studio | Example A: OpenRouter (Many Free Models) | Example B: Google Gemini (OpenAI-Compatible) | Example C: OpenAI |
| :---- | :---- | :---- | :---- |
| **Provider** | Custom OpenAI-compatible (or OpenRouter) | Custom OpenAI-compatible | OpenAI |
| **API Key** | Your key from https\://openrouter.ai/keys (starts with sk-or-...) | Your key from https\://aistudio.google.com/apikey (starts with AIza...) | Your key from https\://platform.openai.com/api-keys (starts with sk-...) |
| **Custom Endpoint (Base URL)** | https\://openrouter.ai/api/v1 | https\://generativelanguage.googleapis.com/v1beta/openai/ | https\://api.openai.com/v1 |
| **Direct Model / Model ID** | e.g. google/gemini-2.0-flash-exp:free or any model ID listed on OpenRouter | e.g. gemini-2.5-flash | e.g. gpt-4o-mini |
| **Available Models** | Tap refresh/fetch after saving the key & endpoint, or enter the Model ID manually above. | Use the model list shown in Ro-Studio or type the exact Gemini model ID. | Auto-loaded once a valid OpenAI API key is saved. |

**Security Tip:** Never share your API key publicly, in screenshots, or in chat messages. If you ever accidentally share a key, delete it immediately on the provider’s website and create a new one.

## **Understanding Every Field (Plain English)**

> * **Provider:** Which AI company you are connecting to (Google, OpenAI, Anthropic, OpenRouter, or Custom OpenAI-compatible).  
> * **API Key:** Your private password/token from that AI provider. Each provider issues its own key.  
> * **Custom Endpoint (Base URL):** The web address where Ro-Studio sends your prompt. Only needed when using *Custom OpenAI-compatible*. Do **not** add /chat/completions at the end unless the app specifically asks for the full URL.  
> * **Direct Model / Model ID:** The exact technical name of the AI model you want to use (for example, gemini-2.5-flash). Use this when you want to type a model name manually instead of picking from a dropdown.  
> * **Available Models:** The list of models Ro-Studio can see from your selected provider.

## **Anthropic Claude (Optional)**

> * **Provider:** Anthropic  
> * **API Key:** Create one at https\://console.anthropic.com/settings/keys (paid credits required).  
> * **Endpoint:** Handled automatically when Anthropic is selected.

## **Story Shorts Workflow (Free / Low-Cost)**

> 1. **World, Props & Camera Cuts:** Ask Ro-Studio’s Assistant (using your Google Gemini key) to write and place your ServerScriptService scene-builder Script and StarterPlayerScripts camera LocalScript.  
> 2. **Voiceover & Background Music:** Generate clean voiceover narration in **ElevenLabs** and pair it with background music.  
> 3. **Record & Edit:** Switch Play mode to **1 Player** (lighter on Android 16 / Xiaomi), tap **Play**, screen-record the scene, then combine the video and ElevenLabs audio in CapCut or VN.

## **Quick Troubleshooting**

> * **401 / Invalid API key:** Re-copy the full key with no extra spaces at the start or end.  
> * **404 / Endpoint error:** Check whether the Custom Endpoint needs or does not need a trailing slash (try .../v1 vs .../v1/).  
> * **Model not found:** Double-check the exact spelling of your **Model ID** against the provider’s model list.  
> * **App closes on Xiaomi / Android 16:** Keep scenes lightweight (fewer heavy Toolbox meshes) and test with **1 Player** mode.