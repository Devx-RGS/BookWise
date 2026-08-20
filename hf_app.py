"""
Gradio wrapper for BookWise AI — used for Hugging Face Spaces deployment.
This file does NOT modify any existing code. It simply wraps the
existing smart_agent in a Gradio Chat UI.
"""
import os
import gradio as gr
from dotenv import load_dotenv

# Load env vars (HF Spaces injects secrets as env vars automatically)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
load_dotenv(os.path.join(BASE_DIR, ".env"))

from smart_agent import agent_executor

def chat(message, history):
    """Handle a user message and return the AI response."""
    # Build message list from history + new message
    formatted = []
    for user_msg, bot_msg in history:
        formatted.append(("user", user_msg))
        formatted.append(("assistant", bot_msg))
    formatted.append(("user", message))

    try:
        response = agent_executor.invoke({"messages": formatted})
        final_content = response["messages"][-1].content
        if isinstance(final_content, list):
            return final_content[0]["text"]
        return final_content
    except Exception as e:
        return f"I couldn't complete that search. Error: {str(e)}"

demo = gr.ChatInterface(
    fn=chat,
    title="📚 BookWise AI",
    description="Your Personal AI Librarian — Ask for book recommendations on any topic!",
    examples=[
        "Suggest me books for growth and motivation",
        "Best science fiction books of all time",
        "Books about philosophy and stoicism",
        "Recommend mystery thriller novels",
    ],
    theme=gr.themes.Soft(
        primary_hue="green",
        neutral_hue="gray",
    ),
)

if __name__ == "__main__":
    demo.launch(server_name="0.0.0.0", server_port=7860)
