import os
import logging
import json
import faiss
import numpy as np
from sentence_transformers import SentenceTransformer

logger = logging.getLogger("RAGEngine")

# Initialize the model (using a small, fast model for demo)
model = SentenceTransformer('all-MiniLM-L6-v2')


class VendorVectorStore:
    def __init__(
        self,
        index_path="knowledge_base/vendor_index.bin",
        metadata_path="knowledge_base/vendor_metadata.json"
    ):
        self.index_path = index_path
        self.metadata_path = metadata_path
        self.dimension = 384  # MiniLM dimension
        self.index = faiss.IndexFlatL2(self.dimension)
        self.metadata = []

    def add_documents(self, documents):
        """
        Embed and add document snippets to FAISS.
        Documents: [{ "text": "...", "metadata": { "vendor": "..." } }]
        """
        texts = [doc['text'] for doc in documents]
        embeddings = model.encode(texts)

        self.index.add(np.array(embeddings).astype('float32'))
        # Store the text along with metadata for retrieval
        self.metadata.extend(documents)
        logger.info(f"Added {len(documents)} documents to the vector store.")

    def search_context(self, query, top_k=2):
        """
        Search for context given a query string.
        """
        if self.index.ntotal == 0:
            return ""

        query_vector = model.encode([query])
        distances, indices = self.index.search(np.array(query_vector).astype('float32'), top_k)

        results = []
        for i in indices[0]:
            if i != -1 and i < len(self.metadata):
                # self.metadata[i] now contains the full doc object
                results.append(self.metadata[i]['text'])

        return "\n".join(results)

    def save(self, source_fingerprint):
        os.makedirs(os.path.dirname(self.index_path), exist_ok=True)
        faiss.write_index(self.index, self.index_path)
        payload = {
            "source_fingerprint": source_fingerprint,
            "metadata": self.metadata
        }
        with open(self.metadata_path, "w", encoding="utf-8") as f:
            json.dump(payload, f, indent=2)

    def load(self):
        if not os.path.exists(self.index_path) or not os.path.exists(self.metadata_path):
            return False

        self.index = faiss.read_index(self.index_path)
        with open(self.metadata_path, "r", encoding="utf-8") as f:
            payload = json.load(f)
        self.metadata = payload.get("metadata", [])
        return True


def _collect_docs(kb_dir):
    docs = []
    fingerprints = []
    for filename in sorted(os.listdir(kb_dir)):
        if not filename.endswith(".txt"):
            continue
        file_path = os.path.join(kb_dir, filename)
        stat = os.stat(file_path)
        fingerprints.append(f"{filename}:{stat.st_mtime_ns}:{stat.st_size}")
        with open(file_path, "r", encoding="utf-8") as f:
            content = f.read()
        # Simple chunking by paragraph/newline for demo
        chunks = [c.strip() for c in content.split("\n") if len(c.strip()) > 10]
        for chunk in chunks:
            docs.append({"text": chunk, "metadata": {"source": filename}})
    return docs, "|".join(fingerprints)


def build_knowledge_base(kb_dir="data/knowledge_base/"):
    """
    Load SLA documents from KB directory and index them.
    """
    if not os.path.exists(kb_dir):
        logger.warning(f"KB directory {kb_dir} not found. RAG context will be empty.")
        return None

    docs, source_fingerprint = _collect_docs(kb_dir)
    if not docs:
        logger.warning("No knowledge-base text documents found. RAG context will be empty.")
        return None

    cache_dir = os.path.join(kb_dir, ".cache")
    vs = VendorVectorStore(
        index_path=os.path.join(cache_dir, "vendor_index.bin"),
        metadata_path=os.path.join(cache_dir, "vendor_metadata.json")
    )

    cache_loaded = False
    if vs.load():
        try:
            with open(vs.metadata_path, "r", encoding="utf-8") as f:
                payload = json.load(f)
            if payload.get("source_fingerprint") == source_fingerprint:
                cache_loaded = True
                logger.info("Loaded cached FAISS index and metadata.")
        except Exception as exc:
            logger.warning(f"Failed to validate cache metadata, rebuilding index. Error: {exc}")

    if not cache_loaded:
        vs = VendorVectorStore(
            index_path=os.path.join(cache_dir, "vendor_index.bin"),
            metadata_path=os.path.join(cache_dir, "vendor_metadata.json")
        )
        vs.add_documents(docs)
        vs.save(source_fingerprint)
        logger.info("Built and cached FAISS index from knowledge-base documents.")

    return vs


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    vs = build_knowledge_base()
    print("Search Result: ", vs.search_context("Cloud Ops SLA?"))
