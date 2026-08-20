"""
Gradio wrapper for BookWise AI — used for Hugging Face Spaces deployment.
This file does NOT modify any existing code. It simply wraps the
existing smart_agent in a Gradio Chat UI.
"""
import os
import gradio as gr
from dotenv import load_dotenv

try:
    import spaces
except ImportError:
    class spaces:
        @staticmethod
        def GPU(fn=None, **kwargs):
            if fn:
                return fn
            return lambda f: f

# Load env vars (HF Spaces injects secrets as env vars automatically)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
load_dotenv(os.path.join(BASE_DIR, ".env"))

from smart_agent import agent_executor

@spaces.GPU
def chat(message, history):
    """Handle a user message and return the AI response."""
    formatted = []
    if history:
        for item in history:
            if isinstance(item, dict):
                formatted.append((item.get("role", "user"), item.get("content", "")))
            elif isinstance(item, (list, tuple)) and len(item) == 2:
                user_msg, bot_msg = item
                if user_msg:
                    formatted.append(("user", str(user_msg)))
                if bot_msg:
                    formatted.append(("assistant", str(bot_msg)))
    formatted.append(("user", str(message)))

    try:
        response = agent_executor.invoke({"messages": formatted})
        final_content = response["messages"][-1].content
        if isinstance(final_content, list):
            return final_content[0]["text"]
        return str(final_content)
    except Exception as e:
        return f"I couldn't complete that search. Error: {str(e)}"

theme = gr.themes.Soft(
    primary_hue="green",
    neutral_hue="gray",
)

with gr.Blocks(title="📚 BookWise AI") as demo:
    gr.ChatInterface(
        fn=chat,
        title="📚 BookWise AI",
        description="Your Personal AI Librarian — Ask for book recommendations on any topic!",
        examples=[
            "Suggest me books for growth and motivation",
            "Best science fiction books of all time",
            "Books about philosophy and stoicism",
            "Recommend mystery thriller novels",
        ],
    )

if __name__ == "__main__":
    demo.launch(server_name="0.0.0.0", server_port=7860, theme=theme)


