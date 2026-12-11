import requests
import base64
from io import BytesIO
import os

OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://127.0.0.1:11434").rstrip("/")

def generate_response(prompt):

    url = f"{OLLAMA_BASE_URL}/api/generate"

    data = {
        "model": "gemma3:4b",
        "prompt": prompt,
        "stream": False
    }

    response = requests.post(
        url,
        json=data,
        timeout=180
    )

    response.raise_for_status()

    return response.json()["response"]


# Test the AI model
if __name__ == "__main__":

    result = generate_response(
        "Explain artificial intelligence in three simple sentences."
    )

    print(result)

# Generate AI response for images
def generate_image_response(image, prompt):

    url = f"{OLLAMA_BASE_URL}/api/generate"

    # Prepare image
    image_copy = image.convert("RGB")
    image_copy.thumbnail((1280, 1280))

    buffer = BytesIO()

    image_copy.save(buffer, format="PNG")

    # Convert image into Base64
    encoded_image = base64.b64encode(
        buffer.getvalue()
    ).decode("utf-8")

    # Send image and question to Gemma 3
    data = {
        "model": "gemma3:4b",
        "prompt": prompt,
        "images": [encoded_image],
        "stream": False
    }

    response = requests.post(
        url,
        json=data,
        timeout=300
    )

    response.raise_for_status()

    return response.json()["response"]

# Generate AI response for images
def generate_image_response(image, prompt):

    url = f"{OLLAMA_BASE_URL}/api/generate"

    # Prepare image
    image_copy = image.convert("RGB")
    image_copy.thumbnail((1280, 1280))

    buffer = BytesIO()

    image_copy.save(buffer, format="PNG")

    # Convert image into Base64
    encoded_image = base64.b64encode(
        buffer.getvalue()
    ).decode("utf-8")

    # Send image and question to Gemma 3
    data = {
        "model": "gemma3:4b",
        "prompt": prompt,
        "images": [encoded_image],
        "stream": False
    }

    response = requests.post(
        url,
        json=data,
        timeout=300
    )

    response.raise_for_status()

    return response.json()["response"]