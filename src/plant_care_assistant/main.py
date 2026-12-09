import json
from pathlib import Path
from langchain_community.document_loaders.csv_loader import CSVLoader
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_chroma import Chroma
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores.utils import filter_complex_metadata
from plant_care_assistant.fetch_plantsolve import save_plantsolve_data

CSV_SOURCES = [
    "data/floradb-houseplants-care-sample/floradb_sample.csv",
    "data/openplantdb/data/plants.csv",
]
PLANTSOLVE_PATH = Path("data/plantsolve/plants.json")
CHROMA_DIR = "chroma_db"


def load_csv_documents():
    return [
        doc
        for path in CSV_SOURCES
        for doc in CSVLoader(file_path=path, encoding="utf-8").load()
    ]


def load_plantsolve_documents():
    if not PLANTSOLVE_PATH.exists():
        save_plantsolve_data()
    plants = json.loads(PLANTSOLVE_PATH.read_text(encoding="utf-8"))
    return [Document(page_content=json.dumps(plant)) for plant in plants]


def load_documents():
    return load_csv_documents() + load_plantsolve_documents()


def split_documents(documents):
    '''Chunk the documents in chunk size of 1000. CSVs will stay as one chunk while PlantSolve
    JSON data will be split into several chunks'''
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
    #vectorstore = build_vectorstore(chunks)
    #retriever = vectorstore.as_retriever(search_type="similarity", search_kwargs={"k": 3})
    #for doc in retriever.invoke("How often should I water a snake plant?"):
    #    print(doc.page_content[:200], "\n---")


if __name__ == "__main__":
    main()
