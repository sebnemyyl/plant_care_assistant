"""Ask plant care questions against the vector store built by main.py
"""

from langchain_chroma import Chroma
from langchain_core.prompts import ChatPromptTemplate
from langchain_huggingface import HuggingFaceEmbeddings
from llm import get_chat_model
from main import chroma_dir, embedding_model

PROMPT = ChatPromptTemplate.from_messages([
    ("system",
     "You are a houseplant care assistant. Answer ONLY from the numbered context below. "
     "Cite sources inline like [1], [2]. If the context does not contain the answer, "
     "say you don't know rather than guessing.\n\nContext:\n{context}"),
    ("human", "{question}"),
])


def load_retriever(k=4):
    embeddings = HuggingFaceEmbeddings(model_name=embedding_model)
    store = Chroma(persist_directory=chroma_dir, embedding_function=embeddings)
    return store.as_retriever(search_kwargs={"k": k})


def format_context(docs):
    """
    Formatting:
    [1] (source: plantsolve, snake-plant)
    Plant: Snake Plant (Dracaena trifasciata)
    Watering: every 2–3 weeks, let soil dry out...

    [2] (source: floradb, 42)
    plant_id: 42
    common_name: Snake plant
    water: low...
    """
    return "\n\n".join(
        f"[{i}] (source: {d.metadata.get('source')}, "
        f"{d.metadata.get('slug') or d.metadata.get('plant_id')})\n{d.page_content}"
        for i, d in enumerate(docs, 1)
    )


def main():
    retriever = load_retriever()
    llm = get_chat_model()

    # Keep asking until the user enters an empty line
    while question := input("\nAsk about your plants (empty to quit): ").strip():
        docs = retriever.invoke(question)
        messages = PROMPT.format_messages(context=format_context(docs), question=question)
        print("\n" + llm.invoke(messages).content)


if __name__ == "__main__":
    main()
