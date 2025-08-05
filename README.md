# 🌐 LangGraph AI Assistant

This project demonstrates a LangGraph-based AI pipeline with two main functionalities: fetching real-time weather data and answering questions from a PDF using Retrieval-Augmented Generation (RAG). The system features a decision-making graph node that intelligently routes user queries to the appropriate agent.

The application includes a Streamlit-based chat interface for user interaction and a FastAPI backend. It leverages LangSmith for LLM evaluation and analysis, ensuring robust and transparent performance.

---

## 📦 Features

- **🧠 LangGraph-based Decision-Making:** A sophisticated pipeline routes queries to the correct agent based on context.
- **📄 RAG with PDF Processing:** Upload and process PDFs into a Qdrant vector store to enable question-answering.
- **🌦️ Real-time Weather Data:** Integrates with the OpenWeatherMap API to provide current weather information for any city.
- **🔗 LangChain Integration:** Utilizes LangChain for both the PDF RAG and OpenWeatherMap API tools.
- **📊 LangSmith Evaluation:** Seamlessly integrates with LangSmith to evaluate and analyze LLM outputs and traces.
- **💬 Interactive UI:** A user-friendly chat interface built with Streamlit.
- **⚙️ Robust Backend:** A modular and tested backend powered by FastAPI.
- **🗃️ Vector Database:** Uses Qdrant for efficient vector storage and retrieval.

---

## 🗂️ Project Structure

.
├── app/
│   ├── react_agent.py      LangChain-based PDF RAG agent
│   ├── graph_agent.py      LangGraph decision-making agent
│   ├── vector_handler.py   Qdrant interface for vector operations
│   └── utils/              Utility scripts (e.g., helpers, configs)
├── tests/                  Unit tests for API and RAG logic
├── streamlit_main.py       Streamlit UI code
├── main.py                 FastAPI backend application
├── requirements.txt        Python dependencies
├── run_app.py              Script to run both backend and frontend
└── README.md               Project documentation (this file)
├── .env.example            Example environment variables file


---

## 🔧 Prerequisites

Before you begin, ensure you have the following installed:

- **Python 3.10+**
- **Qdrant:** Run locally or via a Docker container.
- **API Keys:** You will need keys for OpenWeatherMap, Google (Gemini), and LangSmith.

---

## 📥 Installation

### Using `uv` (recommended)

1. Clone the repository:
   git clone [https://github.com/your-username/langgraph-ai-assistant.git](https://github.com/your-username/langgraph-ai-assistant.git)
   cd langgraph-ai-assistant

Create and activate a virtual environment:

uv venv
source .venv/bin/activate

Install dependencies:
uv pip install -r requirements.txt
Using pip



# === Qdrant Configuration ===
QDRANT_PATH=./qdrant_test_db
QDRANT_COLLECTION=my_documents

# === Embeddings ===
EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2

# === API Keys and Models ===
GOOGLE_API_KEY=your_google_api_key_here
OPENWEATHERMAP_API_KEY=your_openweathermap_api_key_here
GEMINI_MODEL=your_gemini_model_id_here
GEMINI_API_KEY=your_gemini_api_key_here

# === LangSmith Configuration ===
LANGSMITH_TRACING=true
LANGSMITH_API_KEY=your_langsmith_api_key_here
LANGCHAIN_ENDPOINT=https://api.smith.langchain.com
LANGCHAIN_PROJECT=ai-assistant-pipeline

# === Backend URL ===
BACKEND_URL=http://localhost:8060


🚀 Running the Application
To start both the FastAPI backend and the Streamlit frontend with a single command:

python main.py

💻 Usage

Open your browser and navigate to the Streamlit app URL (usually http://localhost:8501).

Use the sidebar to upload a PDF document.

Select the desired agent: React Agent (RAG) for PDF queries or Graph Agent (LangGraph) for weather and PDF queries.

Type your question into the chat box.

Responses will be displayed in the chat interface.


📈 LangSmith Evaluation
The application is configured to send traces to your LangSmith dashboard. This allows for detailed evaluation of LLM responses, including:

RAG answer quality

Weather API response formatting

Overall response consistency

Visit your LangSmith dashboard to view logs and traces.


🧠 Technologies Used
🦜🔗 LangChain: Framework for building LLM applications.

🕸️ LangGraph: Library for building robust, stateful multi-actor applications.

📊 LangSmith: Platform for debugging, testing, and monitoring LLM applications.

🚀 FastAPI: High-performance web framework for the backend API.

🖼️ Streamlit: Python library for building interactive UIs.

📦 Qdrant: High-performance vector database.

🌐 OpenWeatherMap API: For real-time weather data.

