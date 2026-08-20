import os
import sys
import logging
import requests
import chromadb
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.tools import tool
from langgraph.prebuilt import create_react_agent

# Configure logging
logging.basicConfig(
    level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s"
)
logger = logging.getLogger(__name__)

# 1. Load and Validate API Keys
BASE_DIR_AGENT = os.path.dirname(os.path.abspath(__file__))
load_dotenv(os.path.join(BASE_DIR_AGENT, ".env"))
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
BOOKS_API_KEY = os.getenv("BOOKS_API_KEY")

if not GROQ_API_KEY or GROQ_API_KEY == "your_groq_api_key_here":
    logger.error("GROQ_API_KEY is missing or not set. Please check your .env file.")
    sys.exit(1)

if not BOOKS_API_KEY or BOOKS_API_KEY == "your_google_books_api_key_here":
    logger.error("BOOKS_API_KEY is missing or not set. Please check your .env file.")
    sys.exit(1)

# 2. Setup Persistent ChromaDB (Saves data locally on disk)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "chroma_db")
chroma_client = chromadb.PersistentClient(path=DB_PATH)
collection = chroma_client.get_or_create_collection(name="smart_books_cache")


# 3. Intelligent Tool with Cache hit/miss logic
@tool
def smart_book_search(topic: str) -> str:
    """Uses Intelligent RAG Caching to search for 5 books based on the user's topic."""

    logger.info(f"Checking Local Database (Cache) for: '{topic}'")

    db_count = collection.count()
    if db_count > 0:
        results = collection.query(query_texts=[topic], n_results=min(5, db_count))

        # ChromaDB returns a 'distance' score. Lower distance = better match.
        distances = results.get("distances", [[2.0]])[0]

        # If the best match distance is less than 1.2, it's a relevant book
        if distances and distances[0] < 1.2:
            logger.info(
                "CACHE HIT! Found related books in Local DB. Skipping API call."
            )

            result_text = "Here are the top 5 books based on my knowledge base:\n"
            for i, metadata in enumerate(results["metadatas"][0], 1):
                result_text += f"{i}. {metadata['title']} (By {metadata['authors']})\n"
            return result_text

    logger.info("CACHE MISS! Calling Google Books LIVE API...")

    # If DB is empty or no match found, call Google Books API with timeout
    url = f"https://www.googleapis.com/books/v1/volumes?q={topic}&maxResults=5&key={BOOKS_API_KEY}"

    try:
        response = requests.get(url, timeout=10)
    except requests.exceptions.Timeout:
        return "Google Books API took too long to respond. Please try again."
    except requests.exceptions.RequestException as e:
        logger.error(f"API request failed: {e}")
        return "Failed to connect to Google Books API. Please check your internet connection."

    if response.status_code == 200:
        items = response.json().get("items", [])
        if not items:
            return "No books found on the internet for this topic."

        ids = []
        documents = []
        metadatas = []
        result_text = "Here are the top 5 books from the Internet:\n"

        for i, item in enumerate(items, 1):
            book_id = item.get("id")
            info = item.get("volumeInfo", {})
            title = info.get("title", "Unknown Title")
            authors = ", ".join(info.get("authors", ["Unknown Author"]))
            description = info.get("description", "No description")

            # Formatting the text result for the Agent
            result_text += f"{i}. {title} (By {authors})\n"

            # Preparing data to save in ChromaDB
            ids.append(book_id)
            documents.append(f"Title: {title}\nDescription: {description}")
            metadatas.append({"title": title, "authors": authors, "genre": topic})

        # Use upsert instead of add to handle duplicate IDs gracefully
        collection.upsert(documents=documents, metadatas=metadatas, ids=ids)
        logger.info("New books successfully saved to Local Database for future users!")

        return result_text
    else:
        logger.error(f"Google Books API returned status code: {response.status_code}")
        return "Error occurred while fetching data from the API."


# 4. Setup AI Brain (Using Groq 120B model)
llm = ChatGroq(model="openai/gpt-oss-120b", api_key=GROQ_API_KEY)
tools = [smart_book_search]

# System prompt to guide AI behavior
agent_executor = create_react_agent(
    llm,
    tools,
    prompt="""You are BookWise AI, an exacting but warm personal librarian. When the user asks for book suggestions, always use your smart_book_search tool. You MUST always display ALL 5 books returned by the tool — never omit, skip, or summarize any of them. Return polished, useful Markdown that is easy to scan in a chat interface. Start with a single concise sentence reflecting the reader's intent, then use a numbered list of all 5 books. For each book use: **Title** by Author — one specific sentence explaining why it fits. Finish with an optional one-sentence *Best place to start* note. Never invent a title, author, rating, availability, or plot detail. Keep replies under 250 words. Do not use tables, emojis, generic disclaimers, or empty headings. For non-recommendation questions, answer directly with compact, useful Markdown.""",
)

if __name__ == "__main__":
    print("\n==================================")
    print("Welcome to Smart Agent Testing!")
    print("==================================")

    while True:
        user_question = input("\nEnter your question (Type 'exit' to quit): ")
        if user_question.lower() == "exit":
            break

        print("Agent: Thinking and searching...\n")
        response = agent_executor.invoke({"messages": [("user", user_question)]})

        print("\n--- FINAL AI RESPONSE ---")
        final_content = response["messages"][-1].content
        if isinstance(final_content, list):
            print(final_content[0]["text"])
        else:
            print(final_content)
