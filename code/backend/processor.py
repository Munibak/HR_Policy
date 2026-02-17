import os
from typing import List
from langchain_community.document_loaders import PyPDFLoader, Docx2txtLoader, TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document
import fitz  # PyMuPDF
import io
from PIL import Image
import base64
from langchain_ollama import OllamaLLM

def process_documents(file_paths: List[str]) -> List[Document]:
    """
    Loads documents, extracts text AND images (Multimodal), and splits them into chunks.
    """
    documents = []
    
    for file_path in file_paths:
        ext = os.path.splitext(file_path)[1].lower()
        
        # Load text content
        if ext == ".pdf":
            # 1. Standard Text Extraction
            loader = PyPDFLoader(file_path)
            docs = loader.load()
            
            # 2. Multimodal Image Extraction & Captioning
            print(f"Processing images in {file_path}...")
            image_captions = process_images_in_pdf(file_path)
            
            # Append image captions as new "documents" so they can be searched
            if image_captions:
                print(f"Found {len(image_captions)} images. Adding captions to knowledge base.")
                documents.extend(image_captions)
                
            documents.extend(docs)
            
        elif ext == ".docx":
            loader = Docx2txtLoader(file_path)
            documents.extend(loader.load())
        elif ext == ".txt":
            loader = TextLoader(file_path)
            documents.extend(loader.load())
            
    # Split text into chunks
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200,
        separators=["\n\n", "\n", " ", ""]
    )
    
    split_docs = text_splitter.split_documents(documents)
    return split_docs

def process_images_in_pdf(file_path: str) -> List[Document]:
    """
    Extracts images from PDF, generates captions using LLaVA, 
    and returns them as Documents.
    """
    captions = []
    try:
        pdf_document = fitz.open(file_path)
        
        # Initialize Vision Model (LLaVA)
        llm = OllamaLLM(model="llava") 
        
        for page_num in range(len(pdf_document)):
            page = pdf_document[page_num]
            image_list = page.get_images(full=True)
            
            for img_index, img in enumerate(image_list):
                xref = img[0]
                base_image = pdf_document.extract_image(xref)
                image_bytes = base_image["image"]
                
                # Skip tiny images (likely icons/logos)
                if len(image_bytes) < 5000: 
                    continue
                
                # Convert to base64 for Ollama
                img_b64 = base64.b64encode(image_bytes).decode('utf-8')
                
                # Generate Caption using LLaVA
                try:
                    prompt = "Describe this image in detail. If it is a chart or graph, explain the data points and trends."
                    # Note: We pass the image as a list of base64 strings
                    response = llm.invoke(prompt, images=[img_b64])
                    
                    caption_text = f"[IMAGE DESCRIPTION from Page {page_num+1}]: {response}"
                    
                    # Create a Document for this caption
                    doc = Document(
                        page_content=caption_text,
                        metadata={
                            "source": file_path,
                            "page": page_num + 1,
                            "type": "image_caption"
                        }
                    )
                    captions.append(doc)
                    print(f"Generated caption for image on page {page_num+1}")
                    
                except Exception as e:
                    print(f"Failed to caption image: {e}")
                    
    except Exception as e:
        print(f"Error processing PDF images: {e}")
        
    return captions
