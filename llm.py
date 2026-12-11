import base64
import os
from io import BytesIO

import requests


def _generate(prompt, *, images=None, timeout=180):
    base = os.getenv("OLLAMA_BASE_URL", "http://127.0.0.1:11434").rstrip("/")
    model = os.getenv("OLLAMA_MODEL", "gemma3:4b")
    headers = {}
    if base == "https://ollama.com":
        key = os.getenv("OLLAMA_API_KEY")
        if not key:
            raise RuntimeError("Set OLLAMA_API_KEY in the service environment.")
        headers["Authorization"] = f"Bearer {key}"
    payload = {"model": model, "prompt": prompt, "stream": False}
    if images:
        payload["images"] = images
    response = requests.post(f"{base}/api/generate", headers=headers,
                             json=payload, timeout=timeout)
    response.raise_for_status()
    return response.json()["response"]


def generate_response(prompt):
    return _generate(prompt)


def generate_image_response(image, prompt):
    preview = image.convert("RGB")
    preview.thumbnail((1280, 1280))
    buffer = BytesIO()
    preview.save(buffer, format="PNG")
    encoded = base64.b64encode(buffer.getvalue()).decode("ascii")
    return _generate(prompt, images=[encoded], timeout=300)


if __name__ == "__main__":
    print(generate_response("Explain artificial intelligence in three simple sentences."))
