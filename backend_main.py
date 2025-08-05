import os,uvicorn
from pydantic import BaseModel
from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
# from app.vector_handler import QdrantVectorDB
from app.react_agent import SmartAssistantAgent,vector_db_initiator
from app.graph_agent import ChatAgent
from dotenv import load_dotenv
load_dotenv()
app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)
class AskRequest(BaseModel):
    question: str


vector_db = vector_db_initiator()
assistant = SmartAssistantAgent()
graph_agent=ChatAgent(vector_db)


@app.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    try:
        filename = file.filename
        content = await file.read()

        response=vector_db.create_vectors_from_upload(file_bytes=content, filename=filename)

        return JSONResponse(status_code=200, content={"message": response})
    except ValueError as ve:
        raise HTTPException(status_code=400, detail=str(ve))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal Server Error: {str(e)}")


@app.delete("/delete/{filename}")
def delete_file_vectors(filename: str):
    try:
        response=vector_db.delete_by_filename(filename)
        return JSONResponse(status_code=200, content={"message": response})
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal Server Error: {str(e)}")
@app.get("/fetch_files")
def file_fetcher():
    try:
        file_names=vector_db.list_uploaded_filenames()
        return JSONResponse(status_code=200, content={"files":file_names})
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal Server Error: {str(e)}")



@app.post("/ask")
async def ask_question(req: AskRequest):
    if assistant is None:
        raise HTTPException(status_code=500, detail="Assistant is not initialized.")
    
    try:
        response = assistant.ask(req.question)
        return {"answer": response}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
@app.post("/ask_graph")
async def ask_graph_question(req: AskRequest):
    if graph_agent is None:
        raise HTTPException(status_code=500, detail="Graph Assistant is not initialized.")
    
    try:
        response = graph_agent.ask(req.question)
        return {"answer": response}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    
@app.on_event("shutdown")
def shutdown_event():
    vector_db.close()

if __name__=="__main__":
    uvicorn.run(app, host="0.0.0.0", port=8060)
