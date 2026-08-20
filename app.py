import os
import logging
from flask import Flask, render_template, request, jsonify, session
from flask_session import Session
from dotenv import load_dotenv
from smart_agent import agent_executor

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
load_dotenv(os.path.join(BASE_DIR, ".env"))

# Configure logging
logging.basicConfig(
    level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s"
)
logger = logging.getLogger(__name__)
logging.getLogger("werkzeug").setLevel(logging.ERROR)

app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY", os.urandom(24))

# Configure server-side session to bypass 4KB cookie limit
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
app.config["SESSION_TYPE"] = "filesystem"
app.config["SESSION_FILE_DIR"] = os.path.join(BASE_DIR, ".flask_session")
Session(app)


@app.route("/")
def home():
    """Serve the main chat page."""
    return render_template("index.html")


@app.route("/api/chat", methods=["POST"])
def chat():
    """Handle user messages and return AI responses."""
    data = request.get_json()
    user_message = data.get("message", "").strip()

    if not user_message:
        return jsonify({"error": "Empty message"}), 400

    # Limit message length to prevent abuse
    if len(user_message) > 500:
        return jsonify({"error": "Message too long. Max 500 characters."}), 400

    # Per-user chat history using Flask sessions
    if "chat_history" not in session:
        session["chat_history"] = []

    # Add user message to session history
    session["chat_history"].append({"role": "user", "content": user_message})

    # Keep only last 20 messages to prevent memory bloat
    if len(session["chat_history"]) > 20:
        session["chat_history"] = session["chat_history"][-20:]

    try:
        # Format messages for LangChain agent
        formatted = [(msg["role"], msg["content"]) for msg in session["chat_history"]]

        # Call the AI agent
        response = agent_executor.invoke({"messages": formatted})

        # Extract the final answer
        final_content = response["messages"][-1].content
        if isinstance(final_content, list):
            ai_answer = final_content[0]["text"]
        else:
            ai_answer = final_content

        logger.info(
            f"Query: {user_message[:50]}... | Response length: {len(ai_answer)}"
        )

    except Exception as e:
        logger.error(f"Agent error: {e}")
        ai_answer = (
            "Sorry, an error occurred while processing your request. Please try again."
        )

    # Save AI response to session history
    session["chat_history"].append({"role": "assistant", "content": ai_answer})
    session.modified = True

    return jsonify({"response": ai_answer})


@app.route("/api/clear", methods=["POST"])
def clear():
    """Clear chat history for this user."""
    session.pop("chat_history", None)
    return jsonify({"status": "cleared"})


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    print("\n" + "=" * 50)
    print(f"  BookWise AI is running!")
    print(f"  Open http://127.0.0.1:{port} in your browser")
    print("=" * 50 + "\n")
    app.run(host="0.0.0.0", port=port, debug=os.getenv("FLASK_DEBUG", "false").lower() == "true")
