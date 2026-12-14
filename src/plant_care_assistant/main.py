"""
Plant Care Assistant: build a search index of plant care data and answer questions.
Data sources:
    FloraDB sample (CC BY-NC 4.0): one care + pet-toxicity record per plant (CSV).
    PlantSolve (CC BY 4.0): care cards, FAQs, troubleshooting and guide text per plant (JSON).
"""

import json
from pathlib import Path
from langchain_community.document_loaders.csv_loader import CSVLoader
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_chroma import Chroma
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores.utils import filter_complex_metadata
from plant_care_assistant.fetch_plantsolve import save_plantsolve_data
from preprocessing_helper import load_valid_rows

floradb_path = Path("data/floradb-houseplants-care-sample/floradb_sample.csv")
plantsolve_path = Path("data/plantsolve/plants.json")
chroma_dir = "chroma_db"
collection = "plant_care"
embedding_model = "BAAI/bge-base-en-v1.5"

def load_csv_documents():
    """One Document per FloraDB row, skipping rows without plant_id or scientific_name."""
    return [
        Document(
            page_content="\n".join(f"{key}: {value}" for key, value in row.items()),
            metadata={"source": str(floradb_path), "plant_id": row["plant_id"]},
        )
        for row in load_valid_rows(floradb_path)
    ]


def load_plantsolve_documents():
    if not PLANTSOLVE_PATH.exists():
        save_plantsolve_data()
    plants = json.loads(PLANTSOLVE_PATH.read_text(encoding="utf-8"))
    return [Document(page_content=json.dumps(plant)) for plant in plants]


def load_documents():
    return load_csv_documents() + load_plantsolve_documents()


def split_documents(documents):
    '''Chunk the documents in chunk size of 1000'''
    splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
    return splitter.split_documents(documents)


def build_vectorstore(chunks):
    chunks = filter_complex_metadata(chunks)
    embeddings = HuggingFaceEmbeddings(model_name="BAAI/bge-base-en-v1.5")
    return Chroma.from_documents(chunks, embeddings, persist_directory=CHROMA_DIR)


def main():
    documents = load_documents()
    chunks = split_documents(documents)
    print(f"Loaded {len(documents)} documents, split into {len(chunks)} chunks")
    print(f" Lenght of each chunk {[len(c.page_content) for c in chunks]}")
    vectorstore = build_vectorstore(chunks)
    retriever = vectorstore.as_retriever(search_type="similarity", search_kwargs={"k": 3})
    for doc in retriever.invoke("How often should I water a snake plant?"):
        print(doc.page_content[:200], "\n---")


if __name__ == "__main__":
    main()
