# Filename: ollama_bridge.py
from flask import Flask, request, jsonify
import requests
import json

app = Flask(__name__)

# --- Configuration ---
# Make sure your Ollama service is running on this URL
OLLAMA_API_URL = "http://localhost:11434/api/generate" 
MODEL_NAME = "llama3.1" # Change this to the model you pulled

# --- The Core Logic ---
def ask_ollama(prompt):
    """Sends a prompt to the Ollama API and returns the response."""
    payload = {
        "model": MODEL_NAME,
        "prompt": prompt,
        "stream": False # We want the full response at once
    }
    try:
        response = requests.post(OLLAMA_API_URL, json=payload)
        response.raise_for_status() # Raise an exception for bad status codes
        return response.json().get('response', 'Error: No response key from Ollama.')
    except requests.exceptions.RequestException as e:
        return f"Error connecting to Ollama: {e}"

# --- The API Endpoint ---
@app.route('/ask', methods=['POST'])
def handle_ask():
    data = request.json
    if not data or 'prompt' not in data:
        return jsonify({"error": "Missing 'prompt' in request body"}), 400

    user_prompt = data['prompt']
    print(f"Received prompt: {user_prompt}")
    
    ai_response = ask_ollama(user_prompt)
    print(f"Ollama response: {ai_response}")
    
    return jsonify({"response": ai_response})

if __name__ == '__main__':
    print("Starting Ollama Bridge on http://127.0.0.1:5000")
    app.run(port=5000)
