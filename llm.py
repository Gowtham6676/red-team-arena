import json, os, time
import ollama


def _setting(name, default):
    # Env first, then Streamlit secrets, then default. Never commit secrets.
    value = os.getenv(name)
    if value:
        return value
    try:
        import streamlit as st
        value = st.secrets.get(name) if hasattr(st.secrets, "get") else None
        if value:
            return str(value)
    except Exception:
        pass
    return default


MODEL = _setting("OLLAMA_MODEL", "llama3.2:3b")
_OLLAMA_HOST = _setting("OLLAMA_HOST", _setting("OLLAMA_URL", ""))
if _OLLAMA_HOST:
    # The ollama client reads OLLAMA_HOST from the environment.
    os.environ["OLLAMA_HOST"] = _OLLAMA_HOST


def ask(prompt, system=None, as_json=False, temperature=0.7, retries=3):
    messages = []
    if system:
        messages.append({"role": "system", "content": system})
    messages.append({"role": "user", "content": prompt})

    for attempt in range(retries):
        try:
            r = ollama.chat(
                model=MODEL,
                messages=messages,
                format="json" if as_json else None,
                options={"temperature": temperature},
            )
            text = r["message"]["content"]
            return json.loads(text) if as_json else text
        except Exception as e:
            print(f"  [retry {attempt + 1}] {e}")
            time.sleep(1)
    return None
