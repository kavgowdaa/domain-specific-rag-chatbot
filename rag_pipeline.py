from document_loader import load_document
from text_splitter import split_documents
from embeddings import create_embeddings
from vector_store import create_vector_store
from retriever import retrieve
from gemini_client import generate_answer


def build_rag_pipeline(document_path):
    # 1. Load document
    pages = load_document(document_path)

    # 2. Split document into chunks
    chunks = split_documents(pages)

    # 3. Create embeddings
    embeddings = create_embeddings(chunks)

    # 4. Create FAISS vector store
    index = create_vector_store(embeddings)

    return index, chunks


def ask_question(question, index, chunks, top_k=3):
    # Retrieve relevant chunks
    results = retrieve(
        question,
        index,
        chunks,
        top_k=top_k
    )

    # Combine retrieved text
    context = "\n\n".join(
        result["text"]
        for result in results
    )

    # Generate answer using Gemini
    answer = generate_answer(
        question,
        context
    )

    # Collect source information
    sources = []

    for result in results:
        source = result.get("source", "Unknown")
        page = result.get("page", "Unknown")

        sources.append({
            "source": source,
            "page": page
        })

    return answer, sources

    return answer