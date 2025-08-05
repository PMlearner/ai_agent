import os
import warnings
from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langgraph.prebuilt import create_react_agent
from langchain_core.tools import tool
from langchain_community.utilities import OpenWeatherMapAPIWrapper
from app.vector_handler import QdrantVectorDB
load_dotenv()
warnings.filterwarnings("ignore", category=FutureWarning)
os.environ["GOOGLE_API_KEY"] = os.getenv("GOOGLE_API_KEY")
os.environ["OPENWEATHERMAP_API_KEY"] = os.getenv("OPENWEATHERMAP_API_KEY")
db=QdrantVectorDB(path=os.getenv("QDRANT_PATH"),collection_name=os.getenv("QDRANT_COLLECTION"))
def vector_db_initiator():
    global db
    return db


@tool
def rag_pdf(input: str) -> str:
    """Answer any question that is NOT about weather or climate using PDF-based retrieval."""
    retriever =vector_db_initiator().get_langchain_retriever()
    results = retriever.invoke(input)
    print(f"[RAG] Query: {input}")
    if not results:
        return "I'm sorry, I couldn't find any relevant information in the documents."
    return "\n\n".join([doc.page_content for doc in results])

@tool
def weather_api(city: str) -> str:
    """Answer ONLY weather or climate-related questions for a specific location."""
    weather = OpenWeatherMapAPIWrapper()
    result = weather.run(city)
    print(f"[Weather API] Response: {result}")
    return result



class SmartAssistantAgent:
    def __init__(self):
        if not db:
            raise Exception("No Vector database are initiated")
        self.model = init_chat_model("google_genai:gemini-2.0-flash", temperature=0)
        self.db= db
        self.tools = [rag_pdf, weather_api]
        self.agent = self._create_agent()


    def _create_agent(self):
        instruction_prompt = """
        You are a smart assistant.

        Use the following rules:
        - If the user question is ONLY about weather or climate in a city (e.g., "What is the weather in Paris?"), then use the 'weather_api' tool.
        - For all other queries — including general questions, questions that involve documents, or anything NOT related to weather or climate — use the 'rag_pdf' tool.

        Respond accurately based on tool output.
        """
        return create_react_agent(
            model=self.model,
            tools=self.tools,
            prompt=instruction_prompt
        )

    def ask(self, question: str) -> str:
        response = self.agent.invoke({"messages": [{"role": "user", "content": question}]})
        final_response = response["messages"][-1]
        return final_response.content

if __name__ == "__main__":
    
    assistant = SmartAssistantAgent()
    while True:
        user_input = input("Ask me something: ")
        print("Answer:", assistant.ask(user_input))
