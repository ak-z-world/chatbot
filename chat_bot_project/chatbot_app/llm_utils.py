# llm_utils.py
import os
from typing import List, Dict

# Choose backend: "local" or "hf"
USE_BACKEND = os.environ.get("LLM_BACKEND", "local")  # or "hf"

# ------------ Option A: Local with llama-cpp-python (llama.cpp wrapper) ------------
# pip install llama-cpp-python
# Download a GGML model (e.g., llama3/llama-3-8b-ggml variant if available or other ggml builds).
# set env LLAMA_MODEL_PATH=/path/to/ggml-model.bin

def _query_local_llama(messages: List[Dict[str, str]], model_path: str, max_tokens=512, temp=0.2) -> str:
    try:
        from llama_cpp import Llama
    except Exception as e:
        return f"[Local Llama not available: {e}]"

    if not os.path.exists(model_path):
        return f"[Model file not found at {model_path}]"

    # Build prompt: simple combined history
    prompt_parts = []
    for m in messages:
        role = m.get("role")
        content = m.get("content", "")
        if role == "user":
            prompt_parts.append(f"User: {content}")
        else:
            prompt_parts.append(f"Assistant: {content}")
    prompt_parts.append("Assistant:")
    full_prompt = "\n".join(prompt_parts)

    try:
        llama = Llama(model_path=model_path)
        resp = llama.create(
            prompt=full_prompt,
            max_tokens=max_tokens,
            temperature=temp,
            stop=None
        )
        # response is a dict, text in resp['choices'][0]['text']
        return resp.get("choices", [{}])[0].get("text", "").strip()
    except Exception as e:
        return f"[Error running local LLaMA: {e}]"

# ------------ Option B: Hugging Face Inference API ------------
# pip install requests
# set env HF_API_TOKEN=<your_token>
# Use a recommended LLaMA-type instruction model on HF or any instruct model available
def _query_hf_api(messages: List[Dict[str, str]], model_id: str, hf_token: str, max_tokens=512) -> str:
    import requests, json
    url = f"https://api-inference.huggingface.co/models/{model_id}"
    headers = {"Authorization": f"Bearer {hf_token}", "Accept": "application/json"}
    # Build a single prompt from history
    prompt_parts = []
    for m in messages:
        role = m.get("role")
        content = m.get("content", "")
        if role == "user":
            prompt_parts.append(f"User: {content}")
        else:
            prompt_parts.append(f"Assistant: {content}")
    prompt_parts.append("Assistant:") 
    payload = {
        "inputs": "\n".join(prompt_parts),
        "parameters": {"max_new_tokens": max_tokens, "temperature": 0.2}
    }
    r = requests.post(url, headers=headers, json=payload, timeout=60)
    if r.status_code != 200:
        return f"[HF error {r.status_code}: {r.text}]"
    j = r.json()
    # HF returns various shapes; if text is returned:
    if isinstance(j, dict) and "error" in j:
        return f"[HF error: {j['error']}]"
    # If a list with generated_text:
    if isinstance(j, list) and len(j) > 0 and "generated_text" in j[0]:
        return j[0]["generated_text"].strip()
    # else stringify
    return str(j)

# ------------ Public interface ------------
def query_llama_with_history(model_name_or_path: str, chat_history: List[Dict[str, str]]) -> str:
    """
    chat_history = [{"role": "user" or "bot", "content": "..."}, ...]
    model_name_or_path:
      - if USE_BACKEND == "local": expect path to ggml model file
      - if USE_BACKEND == "hf": expect HF model id e.g., "meta-llama/Llama-2-7b-chat" (if available)
    """
    # normalize roles: user->user, bot->assistant
    messages = []
    for entry in chat_history:
        role = entry.get("role")
        content = entry.get("content", "")
        if role == "user":
            messages.append({"role": "user", "content": content})
        else:
            messages.append({"role": "assistant", "content": content})

    if USE_BACKEND == "local":
        model_path = model_name_or_path or os.environ.get("LLAMA_MODEL_PATH", "")
        return _query_local_llama(messages, model_path)
    elif USE_BACKEND == "hf":
        hf_token = os.environ.get("HF_API_TOKEN", "")
        model_id = model_name_or_path or os.environ.get("HF_MODEL_ID", "gpt2")
        return _query_hf_api(messages, model_id, hf_token)
    else:
        return "[Invalid LLM_BACKEND configured]"
