from app.vector_handler import QdrantVectorDB

# Initialize the DB
db = QdrantVectorDB(path="./qdrant_test_db")

print("\n--- Test 1: Create vector from direct page text ---")
db.create_vectors_from_page("This is a test content about LangChain and Qdrant.", {"source": "manual_test", "page": 1})

print("\n--- Test 2: Query the database ---")
print(db.query("LangChain and Qdrant"))

print("\n--- Test 3: Add vectors from a file ---")
with open("sample.txt", "w") as f:
    f.write("llm is a aravind bot which the kiruku buu of ai.")
pdf_path=r"C:\Users\CVHS\Desktop\ipsen_extractor\google_document_ai_v2\unified_version\split_pdfs\document_1_p1-p4.pdf"
with open(pdf_path, "rb") as f:
    pdf_bytes = f.read()
    db.create_vectors_from_upload(pdf_bytes, "report.pdf")
    print("report pdf vector creating")
# with open("sample.txt", "rb") as f:
#     db.create_vectors_from_upload(f.read(), "sample.txt")

print("\n--- Test 4: Query again after file upload ---")
print(db.query("sample text Qdrant"))

print("\n--- Test 5: Get LangChain retriever and retrieve ---")
retriever = db.get_langchain_retriever()
print(retriever.invoke("testing Qdrant retriever"))

print("\n--- Test 6: Delete vectors for sample.txt ---")
db.delete_by_filename("sample.txt")

print("\n--- Test 7: Query after deletion ---")
print(db.query("sample text Qdrant"))
db.close()
