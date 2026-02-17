from langchain_ollama import ChatOllama
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnablePassthrough
from backend.vector_store_local import get_vector_store
from operator import itemgetter
from typing import Dict, Any

def format_docs(docs):
    return "\n\n".join(doc.page_content for doc in docs)

def get_rag_chain(model_name: str = "llama3.2", temperature: float = 0.3):
    """
    Initializes and returns the RAG chain with specified model and temperature.
    """
    import os
    # Use environment variable for Docker compatibility
    ollama_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    
    llm = ChatOllama(
        model=model_name,
        temperature=temperature,
        base_url=ollama_url
    )
    
    vector_store = get_vector_store()
    retriever = vector_store.as_retriever(search_kwargs={"k": 3}) # Reduced k to 3 for memory
    
    # Use standard string (not f-string) to avoid variable resolution issues
    prompt_template = """You are the SmartHR Assistant, a helpful and friendly HR policy advisor.

Your goal is to answer employee questions naturally and concisely based on the provided context.

Guidelines:
- For simple questions (like greetings or yes/no questions), keep answers brief and friendly
- For complex questions, provide clear explanations but avoid unnecessary detail
- Only use bullet points when listing 3+ distinct items (not for every response)
- Match your response length to the question's complexity
- Cite specific policy names when relevant (e.g., "According to the Leave Policy...")
- If the answer isn't in the context, politely say you don't have that information

Previous Conversation (for context only):
{chat_history}

Retrieved Policy Context:
{context}

Question: {question}

Answer (be natural and concise):"""
    
    prompt = ChatPromptTemplate.from_template(prompt_template)
    
    # Build the LCEL chain
    chain = (
        {
            "context": itemgetter("question") | retriever | format_docs, 
            "question": itemgetter("question"),
            "chat_history": itemgetter("chat_history")
        }
        | prompt
        | llm
        | StrOutputParser()
    )
    
    return chain, retriever

def generate_response(
    query: str, 
    chat_history: str = "", 
    model_name: str = "llama3.2", 
    temperature: float = 0.3,
    use_self_consistency: bool = False  # DISABLED by default for speed
) -> Dict[str, Any]:
    """
    Generates a response. Optimized for speed.
    
    Args:
        use_self_consistency: If True, runs 3 iterations and picks best (SLOW but better quality)
                             If False, runs once (FAST - recommended)
    """
    chain, retriever = get_rag_chain(model_name, temperature)
    
    # FAST PATH: Single invocation (default)
    if not use_self_consistency or "1b" in model_name.lower():
        if "1b" in model_name.lower():
            print(f"⚡ Low-RAM Model detected ({model_name}). Using fast mode.")
        else:
            print(f"⚡ Fast mode enabled.")
            
        try:
            res = chain.invoke({"question": query, "chat_history": chat_history})
            source_docs = retriever.invoke(query)
            return {"result": res, "source_documents": source_docs}
        except Exception as e:
            return {"result": f"Error: {str(e)}", "source_documents": []}

    # SLOW PATH: Self-Consistency (3 iterations - only if explicitly enabled)
    responses = []
    print(f"🐌 Self-Consistency enabled (3 iterations). This will be slow...")
    
    for i in range(3):
        try:
            res = chain.invoke({"question": query, "chat_history": chat_history})
            responses.append(res)
        except Exception as e:
            print(f"Error in generation {i}: {e}")
            
    if not responses:
        return {"result": "Error generating response. System might be out of memory.", "source_documents": []}

    # Selection Logic
    valid_responses = [r for r in responses if "cannot find" not in r.lower() and "don't know" not in r.lower()]
    final_answer = max(valid_responses, key=len) if valid_responses else responses[0]

    source_docs = retriever.invoke(query)
    
    return {
        "result": final_answer,
        "source_documents": source_docs
    }
