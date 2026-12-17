import json
from pathlib import Path
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_chroma import Chroma
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores.utils import filter_complex_metadata
from load_datasets import load_floradb, save_plantsolve_data
from preprocessing_helper import plantsolve_to_text

plantsolve_path = Path("data/plantsolve/plants.json")
chroma_dir = "chroma_db"
#collection = "plant_care"
embedding_model = "BAAI/bge-base-en-v1.5"


def load_floradb_documents():
    """Load floradb, clean and reformat it."""
    docs = []
    for row in load_floradb():
        text = "\n".join(f"{k}: {v}" for k, v in row.items())
        docs.append(Document(page_content=text,
                             metadata={"source": "floradb", "plant_id": row["plant_id"]}))
    return docs


def load_plantsolve_documents():
    """Load plantsolve through API connection"""
    if not plantsolve_path.exists():
        save_plantsolve_data()
    plants = json.loads(plantsolve_path.read_text(encoding="utf-8"))
    return [Document(page_content=plantsolve_to_text(p),
                     metadata={"source": "plantsolve", "slug": p.get("slug")})
            for p in plants]


def load_documents():
    return load_floradb_documents() + load_plantsolve_documents()


def chunk_plant(doc, max_chars=1000):
    """Split one plant's text by section, and prefix each chunk with the plant line."""
    header, _, body = doc.page_content.partition("\n")      # "Plant: Aloe Vera (Aloe vera)"
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=max_chars - len(header) - 1,
        chunk_overlap=0,
        separators=["\nTroubleshooting:", "\nFAQ:", "\n", " "],  # sections first, then lines
        keep_separator="start",                                   # keep the section title with its section
    )
    return [
        Document(page_content=f"{header}\n{piece}", metadata=doc.metadata)
        for piece in splitter.split_text(body)
    ]


def split_documents(documents):
    """Chunk PlantSolve plants by section; FloraDB rows are short, so keep each as one chunk."""
    chunks = []
    for doc in documents:
        if doc.metadata.get("source") == "plantsolve":
            chunks.extend(chunk_plant(doc))
        else:
            chunks.append(doc)
    return chunks


def build_vectorstore(chunks):
    chunks = filter_complex_metadata(chunks)
    embeddings = HuggingFaceEmbeddings(model_name="BAAI/bge-base-en-v1.5")
    # Clear the previous run's collection so reruns don't add duplicate chunks
    Chroma(persist_directory=chroma_dir, embedding_function=embeddings).delete_collection()
    return Chroma.from_documents(chunks, embeddings, persist_directory=chroma_dir)


def main():
    documents = load_documents()
    chunks = split_documents(documents)
    print(f"Loaded {len(documents)} documents, split into {len(chunks)} chunks")
    print(f" Lenght of each chunk {[len(c.page_content) for c in chunks]}")
    vectorstore = build_vectorstore(chunks)
    retriever = vectorstore.as_retriever(search_type="similarity", search_kwargs={"k": 3})
    for doc in retriever.invoke("How often should I water a snake plant?"):
        print(doc.page_content[:200], "\n---")
    print("Work is Done")


if __name__ == "__main__":
    main()
