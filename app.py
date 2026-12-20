
import os
from flask import Flask, render_template, request, jsonify
from dotenv import load_dotenv
from google import genai
from google.genai import types
print("App.py is running")
load_dotenv()

app = Flask(__name__)

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("GEMINI_API_KEY is missing in .env")

client = genai.Client(api_key=api_key)

@app.route("/")
def home():
    return render_template("index.html")
    


@app.route("/chat", methods=["POST"])
def chat():
    try:
        data = request.get_json()

        message = data.get("message", "").strip()
        history = data.get("history", [])

        if not message:
            return jsonify({"reply": "Please enter a message."}), 400

        if len(message) > 4000:
            return jsonify({"reply": "Message is too long."}), 400

        # Keep only the latest 10 conversation messages
        history = history[-10:]

        contents = []

        for item in history:
            role = item.get("role")
            text = item.get("text", "")

            if role in ["user", "model"] and isinstance(text, str):
                contents.append(
                    types.Content(
                        role=role,
                        parts=[types.Part.from_text(text=text)]
                    )
                )

        contents.append(
            types.Content(
                role="user",
                parts=[types.Part.from_text(text=message)]
            )
        )

        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=contents,
            config=types.GenerateContentConfig(
                system_instruction=(
                    "You are a friendly and helpful AI assistant. "
                    "Give clear, simple and accurate answers."
                ),
                max_output_tokens=800,
                temperature=0.7
            )
        )

        return jsonify({"reply": response.text or "No response generated."})

    except Exception as e:
        print("Error:", e)
        return jsonify({
            "reply": "Something went wrong. Please try again."
        }), 500


if __name__ == "__main__":
    app.run(debug=True)
  