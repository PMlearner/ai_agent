import os
import hashlib
import logging
import time
from typing import Optional
from uuid import uuid4
from dotenv import load_dotenv
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_qdrant import QdrantVectorStore, RetrievalMode
from qdrant_client import QdrantClient
from qdrant_client.http.models import Distance, VectorParams
from langchain_core.documents import Document
from langchain_community.document_loaders import PyPDFLoader, TextLoader, UnstructuredWordDocumentLoader
import tempfile,json
load_dotenv()


LOG_FILE = os.getenv("LOG_FILE", "qdrant_app.log")
logging.basicConfig(
    filename=LOG_FILE,
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

class QdrantVectorDB:
    def __init__(self,collection_name:str=None,path:str=None):
        start_time = time.time()

        self.path = path if path else os.getenv("QDRANT_PATH", "langchain_qdrant")
        self.collection_name = collection_name if collection_name else os.getenv("QDRANT_COLLECTION", "my_documents")
        self.client = QdrantClient(path=self.path)

        embedding_model = os.getenv("EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2")
        self.embeddings = HuggingFaceEmbeddings(model_name=embedding_model)

        self.hash_dir = os.path.join(self.path, "file_hashes")
        os.makedirs(self.hash_dir, exist_ok=True)

        self.mapping_file = os.path.join(self.hash_dir, "filename_map.json")
        if not os.path.exists(self.mapping_file):
            with open(self.mapping_file, "w") as f:
                json.dump({}, f)

        try:
            self.client.create_collection(
                collection_name=self.collection_name,
                vectors_config=VectorParams(
                    size=len(self.embeddings.embed_query("test")),
                    distance=Distance.COSINE
                ),
            )
        except Exception:
            print("Already Collection Exists")
            pass

        self.vector_store = QdrantVectorStore(
            client=self.client,
            collection_name=self.collection_name,
            embedding=self.embeddings,
            retrieval_mode=RetrievalMode.DENSE,
        )

        logging.info("Initialized QdrantVectorDB")
        print(f"Init completed in {time.time() - start_time:.2f} seconds")

    def _calculate_bytes_hash(self, file_bytes: bytes) -> str:
        return hashlib.sha256(file_bytes).hexdigest()

    def _is_duplicate(self, file_bytes: bytes, filename: str) -> bool:
        start_time = time.time()

        file_hash = self._calculate_bytes_hash(file_bytes)
        hash_file_path = os.path.join(self.hash_dir, file_hash + ".hash")

        with open(self.mapping_file, "r") as f:
            filename_map = json.load(f)

        if os.path.exists(hash_file_path):
            logging.info(f"Duplicate file detected with hash: {file_hash}")
            return True

        with open(hash_file_path, "w") as f:
            f.write("uploaded")

        # Update mapping
        filename_map[filename] = file_hash
        with open(self.mapping_file, "w") as f:
            json.dump(filename_map, f)

        logging.info(f"New file hash and mapping recorded for: {filename}")
        print(f"_is_duplicate executed in {time.time() - start_time:.2f} seconds")
        return False


    def create_vectors_from_page(self, page_text: str, metadata: dict):
        start_time = time.time()
        document = Document(page_content=page_text, metadata=metadata)
        self.vector_store.add_documents(documents=[document], ids=[str(uuid4())])
        logging.info(f"Created vector for page {metadata.get('page')} of {metadata.get('source')}")
        print(f"create_vectors_from_page executed in {time.time() - start_time:.2f} seconds")
    def close(self):
        try:
            self.client.close()
            logging.info("client closed successfully.")
        except Exception as e:
            logging.error(f"Error closing client: {e}")

    def create_vectors_from_upload(self, file_bytes: bytes, filename: str):
        try:
            start_time = time.time()

            if self._is_duplicate(file_bytes,filename):
                print("Duplicate file detected. Skipping vector creation.")
                return f"Already  {filename} Is exists"

            with tempfile.NamedTemporaryFile(delete=False) as tmp:
                tmp.write(file_bytes)
                tmp_path = tmp.name

            ext = os.path.splitext(filename)[-1].lower()
            if ext == ".pdf":
                loader = PyPDFLoader(tmp_path)
            elif ext == ".txt":
                loader = TextLoader(tmp_path)
            elif ext in [".doc", ".docx"]:
                loader = UnstructuredWordDocumentLoader(tmp_path)
            else:
                os.remove(tmp_path)
                raise ValueError("Unsupported file type")

            docs = loader.load()
            os.remove(tmp_path)

            for i, doc in enumerate(docs, start=1):
                metadata = {"source": filename, "page": i}
                self.create_vectors_from_page(doc.page_content, metadata)

            logging.info(f"Vectors created for file: {filename}")
            print(f"create_vectors_from_upload executed in {time.time() - start_time:.2f} seconds")
            return f"Vectors created for {filename}"
        except Exception as e:
            print("Failed to create a vector:",str(e))
            return f"Failed to create a vecor for {filename},reason:{str(e)}"

    def get_langchain_retriever(self, k: int = 3):
        start_time = time.time()
        retriever = self.vector_store.as_retriever(search_type="similarity", search_kwargs={"k": k})
        logging.info("Retriever created")
        print(f"get_langchain_retriever executed in {time.time() - start_time:.2f} seconds")
        return retriever

    def query(self, query: str, k: int = 3):
        start_time = time.time()
        results = self.vector_store.similarity_search(query, k=k)
        logging.info(f"Query executed: {query}")
        print(f"query executed in {time.time() - start_time:.2f} seconds")
        return [(res.page_content, res.metadata) for res in results]

    def delete_by_filename(self, filename: str):
        try:
            with open(self.mapping_file, "r") as f:
                filename_map = json.load(f)

            file_hash = filename_map.get(filename)
            if not file_hash:
                logging.warning(f"No hash mapping found for: {filename}")
            else:
                hash_file_path = os.path.join(self.hash_dir, f"{file_hash}.hash")
                if os.path.exists(hash_file_path):
                    os.remove(hash_file_path)
                    logging.info(f"Deleted hash file: {hash_file_path}")
                else:
                    logging.warning(f"No hash file to delete for hash: {file_hash}")

                filename_map.pop(filename)
                with open(self.mapping_file, "w") as f:
                    json.dump(filename_map, f)

            # Delete vector data by filename as before
            points = self.client.scroll(collection_name=self.collection_name, scroll_filter=None, limit=1000)[0]
            ids_to_delete = [p.id for p in points if p.payload.get("metadata", {}).get("source") == filename]

            if ids_to_delete:
                self.vector_store.delete(ids=ids_to_delete)
                logging.info(f"Deleted {len(ids_to_delete)} vectors for file: {filename}")
                return f"Deleted {len(ids_to_delete)} vectors for file: {filename}"
            else:
                logging.info(f"No vectors found for file: {filename}")
                return f"No vectors found for file: {filename}"

        except Exception as e:
            logging.error(f"Error deleting file: {e}")
            return f"Failed to delete vectors for {filename}"

    def list_uploaded_filenames(self):
        """Return a list of all uploaded filenames based on the filename-hash mapping."""
        try:
            with open(self.mapping_file, "r") as f:
                filename_map = json.load(f)
            return list(filename_map.keys())
        except Exception as e:
            logging.error(f"Error listing uploaded filenames: {e}")
            return []
