from pypdf import PdfReader
from sentence_transformers import SentenceTransformer
import chromadb

def read_pdf(file_path):
    # PdfReader opens the PDF file
    reader = PdfReader(file_path)
    
    # This will hold all the text from every page
    full_text = ""
    
    # Loop through every page and extract text
    for page in reader.pages:
        full_text += page.extract_text()
    
    return full_text

def split_into_chunks(text, chunk_size=1000):
    # We'll store all chunks in this list
    chunks = []
    
    # Start form the beginning of the text
    start = 0
    
    while start < len(text):
        # Take 500 characters at a time
        end = start + chunk_size
        chunk = text[start:end]
        chunks.append(chunk)
        
        # Move forward — but go back 50 characters
        # so chunks overlap slightly
        # This prevents important info from being cut off at the edge
        start = end - 50
        
    return chunks

# Load the embedding model
# This runs locally on your computer — no API needed
embedding_model = SentenceTransformer('all-MiniLM-L6-v2')

def create_vector_store(chunks, collection_name):
    
    # Create a ChromaDB client that stores data on your computer
    chroma_client = chromadb.PersistentClient(path="./chroma_store")
    
    # Create a collection — think of it like a table in a database
    # get_or_create means: use existing one if it exists, make new if not
    collection = chroma_client.get_or_create_collection(name = collection_name)
    
    #Check if collection already has data
    existing = collection.count()
    
    if existing > 0:
        print(f"Found {existing} existing chunks — skipping processing!")
        return collection
    
    print(f"Converting {len(chunks)} chunks to numbers...")
    
    # Convert all chunks to numbers at once
    embedding = embedding_model.encode(chunks).tolist()
    
    # Store each chunk with its numbers in ChromaDB
    collection.add(
        documents=chunks,
        embeddings=embedding,
        ids=[f"chunks_{i}" for i in range(len(chunks))]
    )
    
    print("Stored in vector database successfully!")
    return collection


from google import genai
from google.genai import types
import os
from dotenv import load_dotenv

load_dotenv("../.env")
API_KEY = os.getenv("GEMINI_API_KEY")
gemini_client = genai.Client(api_key=API_KEY)

def ask_question(question, colllection):
    # Step 1: Convert the question to numbers
    question_embedding = embedding_model.encode([question]).tolist()
    
    # Step 2: Find the 3 most relevant chunks in ChromaDB
    results = colllection.query(
        query_embeddings = question_embedding,
        n_results = 5
    )
    
    # Step 3: Get the actual text of those chunks
    relevant_chunks = results['documents'][0]
    
    # Step 4: Join them into one context string
    context = "\n\n".join(relevant_chunks)
    
    # Step 5: Build the prompt with context + question
    prompt = f"""
    Answer the question based ONLY on the context below.
    If the answer is not in the context, say "I cannot find that information."
    
    CONTEXT:
    {context}
    
    QUESTION:
    {question}
    """
    
    # Step 6: Send to Gemini and get answer
    response = gemini_client.models.generate_content(
        model = "gemini-3.1-flash-lite",
        contents=prompt
    )
    
    return response.text

def main():
    print("=== PDF Chatbot ===\n")
    
    pdf_name = input("Enter pdf name that available in document directory with .pdf extension: \n")
    
    # Path to your PDF
    pdf_path = f"documents/{pdf_name}"
    
    # create collection name from pdf name
    collection_name = pdf_name.replace(".pdf", "")
    
    print("Reading your PDF...")
    try:
        text = read_pdf(pdf_path)
    except FileNotFoundError:
        print(f"Could not find '{pdf_name}' in documents folder.")
        print("Make sure the file exists and the name is correct.")
        return
    
    print("Splitting into chunks...")
    chunks = split_into_chunks(text)
    print(f"Created {len(chunks)} chunks\n")
    
    print("Setting up vector database...")
    collection = create_vector_store(chunks, collection_name)
    
    print("\nReady! Ask me anything about your PDF.")
    print("Type 'quit' to exit.\n")
    
    while True:
        question = input("You: ").strip()
        
        if not question:
            continue
            
        if question.lower() == "quit":
            print("Goodbye!")
            break
        
        answer = ask_question(question, collection)
        print(f"\nBot: {answer}\n")

if __name__ == "__main__":
    main()