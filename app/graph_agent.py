import os
import logging
from typing import Optional, Dict, Any, List
from typing_extensions import TypedDict
from dotenv import load_dotenv

from langgraph.graph import StateGraph, END
from langchain_core.messages import HumanMessage
from langchain.chat_models import init_chat_model
from langchain_community.utilities import OpenWeatherMapAPIWrapper
# from vector_handler import QdrantVectorDB
from langchain.schema import Document
import os
load_dotenv()
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)
os.environ["OPENWEATHERMAP_API_KEY"] = os.getenv("OPENWEATHERMAP_API_KEY")

# ------------------- State Type -------------------
class AgentState(TypedDict):
    query: str
    decision: Optional[str]
    weather_data: Optional[Dict[str, Any]]
    retrieved_docs: Optional[List[Document]]
    final_response: Optional[str]
    error: Optional[str]
    city:Optional[str]

# ------------------- ChatAgent Pipeline -------------------
class ChatAgent:
    def __init__(self,db=None):
        self.llm = init_chat_model(os.getenv("GEMINI_MODEL", "google_genai:gemini-2.0-flash"))
        self.weather_api = OpenWeatherMapAPIWrapper()
        self.vector_db =db

        self.graph = self._build_graph()

    def _build_graph(self):
        workflow = StateGraph(AgentState)

        workflow.add_node("decision_maker", self.decision_maker_node)
        workflow.add_node("weather_fetcher", self.weather_fetcher_node)
        workflow.add_node("pdf_retriever", self.pdf_retriever_node)
        workflow.add_node("response_generator", self.response_generator_node)

        workflow.set_entry_point("decision_maker")
        workflow.add_conditional_edges("decision_maker", self.route_decision, {
            "weather": "weather_fetcher",
            "pdf": "pdf_retriever",
            "unknown": "response_generator"
        })
        workflow.add_edge("weather_fetcher", "response_generator")
        workflow.add_edge("pdf_retriever", "response_generator")
        workflow.add_edge("response_generator", END)

        return workflow.compile()

    # ------------------- Nodes -------------------
    def decision_maker_node(self, state: AgentState) -> AgentState:
        query = state["query"].lower()
        if any(k in query for k in ["weather", "temperature", "climate", "forecast"]):
            decision = "weather"
        elif any(k in query for k in ["document", "pdf", "information", "about"]):
            decision = "pdf"
        else:
            prompt = (
                """
        You are a smart assistant.

        Use the following rules:
        - If the user question is ONLY about weather or climate in a city (e.g., "What is the weather in Paris?"), then use the 'weather' tool.
        - For all other queries — including general questions, questions that involve documents, or anything NOT related to weather or climate — use the 'pdf' tool.

        Respond accurately based on tool output.
        """
                f"Query: {state['query']}\nOnly respond with one word."
            )
            try:
                result = self.llm.invoke([HumanMessage(content=prompt)])
    
                decision = result.content
            except Exception as e:
                logger.warning(f"Decision fallback due to error: {e}")
                decision = "unknown"

        logger.info(f"Decision made: {decision}")
        return {**state, "decision": decision}
    def city_extraction_node(self, state: AgentState) -> AgentState:
            prompt = f"""You are a helpful assistant. Extract only the city name from the following user query:

        Query: "{state['query']}"

        Return only the city name as a single word or phrase. No extra text or explanation.
        """
            try:
                logger.info("Extracting city using LLM...")
                response = self.llm.invoke([HumanMessage(content=prompt)])
                print(response.content)
                city =response.content
                logger.info(f"LLM-extracted city: {city}")
                print("Extracted city:",city)
                return city
            except Exception as e:
                logger.error(f"City extraction failed: {e}")
                return "City extraction failed: {e}"


    def weather_fetcher_node(self, state: AgentState) -> AgentState:
        try:
            logger.info("Weather API invoked")
            city = self.city_extraction_node(state)
            print("city in weather api:",city)
            if not city:
                return {**state, "error": "City not found in state."}

            result = self.weather_api.run(city)
            return {**state, "weather_data": result}
        except Exception as e:
            logger.error(f"Weather API failed: {e}")
            return {**state, "error": f"Weather API failed: {e}"}


    def pdf_retriever_node(self, state: AgentState) -> AgentState:
        try:
            retriever = self.vector_db.get_langchain_retriever()
            docs = retriever.invoke(state["query"])
            if not docs:
                return  {**state, "retrieved_docs":"I'm sorry, I couldn't find any relevant information in the documents."}
            return {**state, "retrieved_docs": "\n\n".join([doc.page_content for doc in docs])}
        except Exception as e:
            return {**state, "error": str(e)}

    def response_generator_node(self, state: AgentState) -> AgentState:
        try:
            if state.get("error"):
                return {**state, "final_response": f"Error: {state['error']}"}

            if state["decision"] == "weather" and state.get("weather_data"):
                prompt = f"""User asked: {state['query']}. Provide a weather-based response:\n{state['weather_data']}"""
            elif state["decision"] == "pdf" and state.get("retrieved_docs"):
                docs = state["retrieved_docs"]
                prompt = f"""User asked: {state['query']}. Provide a helpful answer from the following documents:\n{docs},if no relavant document then dont answer your own just say sorry there is no related documents found like that """
            else:
                prompt = (
                    f"The user asked: {state['query']}\n"
                    "I can assist with:\n"
                    "- Weather queries (e.g., 'What's the weather in Paris?')\n"
                    "- Questions about uploaded PDF documents\n"
                )

            result = self.llm.invoke([HumanMessage(content=prompt)])
            return {**state, "final_response": result.content}
        except Exception as e:
            return {**state, "final_response": f"Response generation failed: {str(e)}"}

    def route_decision(self, state: AgentState) -> str:
        return state["decision"]

    # ------------------- Public Method -------------------
    def ask(self, query: str) -> str:
        state = self.graph.invoke({"query": query})
        return state["final_response"]


# ------------------- CLI -------------------
if __name__ == "__main__":
    agent = ChatAgent()
    # while True:
    #     question = input("You: ")
    #     response = agent.ask(question)
    #     print("Bot:", response)
    try:
        # Get image bytes from LangGraph's Mermaid drawing
        img_bytes = agent.graph.get_graph().draw_mermaid_png()
        
        # Save it as a PNG file
        with open("graph_visual.png", "wb") as f:
            f.write(img_bytes)

        print("Graph saved as 'graph_visual.png'")
        
        # Optionally display in IPython notebook
        from IPython.display import Image, display
        display(Image("graph_visual.png"))

    except Exception as e:
        print("Error saving or displaying graph:", e)