import requests
from .config import SYSTEM_PROMPT, OLLAMA_BASE_URL, OLLAMA_MODEL, env
from .language_interface import system_instruction


def available_providers():
    providers = ["ollama"]
    for key, name in [("OPENAI_API_KEY", "openai"), ("ANTHROPIC_API_KEY", "claude"),
                      ("GEMINI_API_KEY", "gemini"), ("MOONSHOT_API_KEY", "kimi")]:
        if env(key):
            providers.append(name)
    return providers


def chat_with_metadata(messages, provider="ollama"):
    """Return visible text and optional provider metadata.

    Kimi reasoning_content is retained in local history for multi-turn continuity,
    but is never returned to the browser.
    """
    msgs = [{"role": "system", "content": SYSTEM_PROMPT + "\n\n" + system_instruction()}] + messages
    if provider == "ollama":
        response = requests.post(OLLAMA_BASE_URL.rstrip("/") + "/api/chat",
            json={"model": OLLAMA_MODEL, "messages": msgs, "stream": False}, timeout=180)
        response.raise_for_status()
        return response.json()["message"]["content"], None

    if provider == "openai":
        from openai import OpenAI
        client = OpenAI(api_key=env("OPENAI_API_KEY"))
        r = client.chat.completions.create(model=env("OPENAI_MODEL", "gpt-4.1-mini"), messages=msgs)
        return r.choices[0].message.content or "", None

    if provider == "kimi":
        from openai import OpenAI
        client = OpenAI(api_key=env("MOONSHOT_API_KEY"),
                        base_url=env("MOONSHOT_BASE_URL", "https://api.moonshot.ai/v1"))
        r = client.chat.completions.create(
            model=env("KIMI_MODEL", "kimi-k3"), messages=msgs,
            max_completion_tokens=int(env("KIMI_MAX_COMPLETION_TOKENS", "4096")),
            extra_body={"reasoning_effort": env("KIMI_REASONING_EFFORT", "max")})
        message = r.choices[0].message
        raw = message.model_dump(exclude_none=True)
        metadata = {k: raw[k] for k in ("reasoning_content", "tool_calls") if raw.get(k)}
        return message.content or "", metadata or None

    if provider == "claude":
        import anthropic
        client = anthropic.Anthropic(api_key=env("ANTHROPIC_API_KEY"))
        r = client.messages.create(model=env("ANTHROPIC_MODEL", "claude-sonnet-4-20250514"),
            max_tokens=1800, system=SYSTEM_PROMPT + "\n\n" + system_instruction(),
            messages=[m for m in messages if m["role"] in ("user", "assistant")])
        return "".join(x.text for x in r.content if getattr(x, "type", "") == "text"), None

    if provider == "gemini":
        from google import genai
        client = genai.Client(api_key=env("GEMINI_API_KEY"))
        transcript = "\n\n".join(f'{m["role"]}: {m["content"]}' for m in messages)
        r = client.models.generate_content(model=env("GEMINI_MODEL", "gemini-2.5-flash"),
            contents=SYSTEM_PROMPT + "\n\n" + system_instruction() + "\n\n" + transcript)
        return r.text or "", None
    raise ValueError("Provedor desconhecido.")


def chat(messages, provider="ollama"):
    return chat_with_metadata(messages, provider)[0]
