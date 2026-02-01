# Filename: ollama_bridge.py
from flask import Flask, request, jsonify
import requests
import json

app = Flask(__name__)

# --- Configuration ---
OLLAMA_API_URL = "http://localhost:11434/api/generate"
MODEL_NAME = "deepseek-r1:1.5b" # We chose this one for speed!

def ask_ollama(prompt):
    """Sends a prompt to the Ollama API and returns the response."""
    payload = {
        "model": MODEL_NAME,
        "prompt": prompt,
        "stream": False
    }
    try:
        response = requests.post(OLLAMA_API_URL, json=payload)
        response.raise_for_status() # Check for HTTP errors
        # The response from Ollama is a JSON object with a 'response' key.
        return response.json().get('response', 'Error: No response key from Ollama.')
    except requests.exceptions.RequestException as e:
        return f"Error connecting to Ollama: {e}"

@app.route('/ask', methods=['POST'])
def handle_ask():
    data = request.json
    if not data or 'prompt' not in data:
        return jsonify({"error": "Missing 'prompt' in request body"}), 400

    user_prompt = data['prompt']
    print(f"Received prompt from Luanti: '{user_prompt}'")
    
    ai_response = ask_ollama(user_prompt)
    print(f"Ollama response: '{ai_response}'")
    
    # Luanti expects the response in a JSON object with a 'response' key.
    return jsonify({"response": ai_response})

if __name__ == '__main__':
    print("Starting Ollama Bridge on http://127.0.0.1:5000")
    print("Make sure Ollama is running in another terminal ('ollama serve')")
    app.run(port=5000)
