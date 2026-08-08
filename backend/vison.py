from flask import Flask, request, jsonify,send_from_directory
from openai import OpenAI
import os
import requests
from supabase import create_client

app = Flask(__name__)

const res = await fetch('/api/think', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ message: msg })
});

# === SUPABASE ===
SUPABASE_URL = os.environ.get("https://hnqmoptokpedpczudaeb.supabase.co/rest/v1/")
SUPABASE_KEY = os.environ.get("sb_publishable_AeeqpBL6y3X1Z5WGupXV7Q_6nBj-sHr")
supabase = create_client(SUPABASE_URL, SUPABASE_KEY)

# === NVIDIA API ===
client = OpenAI(
    base_url="https://integrate.api.nvidia.com/v1",
    api_key=os.environ.get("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")
)

def get_conversation_history(limit=20):
    response = supabase.table('messages') \
        .select('*') \
        .order('created_at', desc=True) \
        .limit(limit) \
        .execute()
    return [{"role": msg["role"], "content": msg["content"]} for msg in reversed(response.data)]

def save_message(role, content):
    supabase.table('messages').insert({"role": role, "content": content}).execute()

@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({"status": "ok", "service": "Vison"})

@app.route("/api/think", methods=["POST"])
def think():
    data = request.get_json()
    user_message = data.get("message", "")
    if not user_message:
        return jsonify({"reply": "Say something, bro."})

    save_message('user', user_message)
    conversation_history = get_conversation_history()

    try:
        response = client.chat.completions.create(
            model="nvidia/nemotron-3-ultra-550b-a55b",
            messages=conversation_history,
            temperature=0.7,
            max_tokens=256
        )
        reply = response.choices[0].message.content
        save_message('assistant', reply)
        return jsonify({"reply": reply})
    except Exception as e:
        return jsonify({"reply": f"Vison is offline: {str(e)}"}), 500

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
