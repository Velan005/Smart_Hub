
import os
import tempfile
from typing import Optional, List
from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from langchain.text_splitter import RecursiveCharacterTextSplitter
from sentence_transformers import SentenceTransformer
import chromadb
import PyPDF2
from dotenv import load_dotenv
from pydantic import BaseModel
from app.rag_core import RagEngine
import requests
from bs4 import BeautifulSoup
from youtube_transcript_api import YouTubeTranscriptApi
from urllib.parse import urlparse, parse_qs
import wikipedia

# Load environment variables
load_dotenv()

# -----------------------------
# Setup
# -----------------------------

app = FastAPI()

# CORS logic
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Embedding model
embedder = SentenceTransformer("all-MiniLM-L6-v2")

# Vector DB
client = chromadb.PersistentClient(path="vector_db")
collection = client.get_or_create_collection("docs")

# RAG Engine (Groq)
rag = RagEngine()

# -----------------------------
# Models
# -----------------------------

class QuizRequest(BaseModel):
    topic: str
    context_filter: Optional[str] = None 
    difficulty: str = "medium"
    num_questions: int = 5

class AskRequest(BaseModel):
    question: str

class UrlRequest(BaseModel):
    url: str
    notebook_id: Optional[str] = None
    name: Optional[str] = None

# -----------------------------
# Utility: Extract Text
# -----------------------------

def get_youtube_video_id(url):
    """
    Examples:
    - http://youtu.be/SA2iWivDJiE
    - http://www.youtube.com/watch?v=_oPAwA_Udwc&feature=feedu
    - http://www.youtube.com/embed/SA2iWivDJiE
    - http://www.youtube.com/v/SA2iWivDJiE?version=3&amp;hl=en_US
    """
    query = urlparse(url)
    if query.hostname == 'youtu.be':
        return query.path[1:]
    if query.hostname in ('www.youtube.com', 'youtube.com'):
        if query.path == '/watch':
            p = parse_qs(query.query)
            return p['v'][0]
        if query.path[:7] == '/embed/':
            return query.path.split('/')[2]
        if query.path[:3] == '/v/':
            return query.path.split('/')[2]
    return None

def extract_youtube_transcript(video_id: str):
    try:
        print(f"Fetching transcript list for YouTube Video: {video_id}")
        transcript_list = YouTubeTranscriptApi.list_transcripts(video_id)
        
        # Priority: 
        # 1. Manual English
        # 2. Auto-generated English
        # 3. Any other language -> Translated to English
        
        transcript = None
        
        try:
           transcript = transcript_list.find_transcript(['en'])
        except:
            # If no English, get the first available one
            for t in transcript_list:
                transcript = t
                break
        
        if transcript:
            # If not english, translate
            if not transcript.is_translatable and transcript.language_code != 'en':
                # Can't translate, use as is
                pass
            elif transcript.language_code != 'en':
                try:
                    transcript = transcript.translate('en')
                except Exception as e:
                    print(f"Translation failed: {e}")

            full_data = transcript.fetch()
            full_transcript = " ".join([t['text'] for t in full_data])
            return f"YouTube Video Transcript ({transcript.language_code}):\n\n{full_transcript}"
            
        return "Error: No transcript found for this video."

    except Exception as e:
        print(f"Error fetching YouTube transcript: {e}")
        return f"Error: Could not retrieve YouTube transcript. The video might not have captions enabled. ({str(e)})"

def crawl_website_content(url: str):
    try:
        # Mock a browser to avoid some anti-bot blocks
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
        }
        response = requests.get(url, headers=headers, timeout=15)
        response.raise_for_status()
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Remove scripts, styles, nav, footer to get clean text
        for tag in soup(["script", "style", "nav", "footer", "header", "aside"]):
            tag.decompose()
            
        text = soup.get_text()
        
        # Clean up whitespace
        lines = (line.strip() for line in text.splitlines())
        chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
        text = '\n'.join(chunk for chunk in chunks if chunk)
        
        return f"Website Content ({url}):\n\n{text}"
    except Exception as e:
        print(f"Error scraping URL: {e}")
        return ""

def fetch_wikipedia_content(query: str):
    try:
        # Remove 'wikipedia:' prefix if present
        topic = query.replace("wikipedia:", "").strip()
        print(f"Searching Wikipedia for: {topic}")
        
        # Get content
        # auto_suggest=False prevents weird redirects for slight misspellings, but explicit is better
        page = wikipedia.page(topic, auto_suggest=True)
        return f"Wikipedia Article ({page.title}):\n\n{page.content}"
    except wikipedia.exceptions.DisambiguationError as e:
        return f"Error: Wikipedia query is ambiguous. Possible options: {', '.join(e.options[:5])}"
    except wikipedia.exceptions.PageError:
        return f"Error: Wikipedia page '{topic}' not found."
    except Exception as e:
        return f"Error fetching Wikipedia: {e}"

def process_url_content(url_or_query: str):
    # 1. Check for Wikipedia special prefix
    if url_or_query.lower().startswith("wikipedia:"):
        return fetch_wikipedia_content(url_or_query)

    # 2. Check for YouTube
    video_id = get_youtube_video_id(url_or_query)
    if video_id:
        return extract_youtube_transcript(video_id)
    
    # 3. Fallback to Website
    return crawl_website_content(url_or_query)

def extract_pdf_text(pdf_bytes):
    with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
        try:
            tmp.write(pdf_bytes)
            tmp_path = tmp.name
        finally:
            tmp.close()

    try:
        reader = PyPDF2.PdfReader(tmp_path)
        full_text = ""

        # Using len(reader.pages) is safer for older versions
        for page in reader.pages:
            txt = page.extract_text()
            if txt:
                full_text += txt + "\n"
        return full_text
    finally:
        # Clean up the temp file
        if os.path.exists(tmp_path):
            os.remove(tmp_path)


# -----------------------------
# Endpoints
# -----------------------------

@app.get("/")
async def read_root():
    return {"message": "Smart Study Hub Backend (Groq Powered) is ready!"}

@app.get("/health_check")
async def health_check():
    status = {
        "status": "ok",
        "services": {
            "llm_api": {"status": "unknown", "message": ""},
            "vector_db": {"status": "unknown", "message": ""},
            "youtube_scraper": {"status": "unknown", "message": ""},
            "web_scraper": {"status": "unknown", "message": ""}
        }
    }
    
    # 1. Check Groq API
    try:
        # Simple generation test
        test_msg = rag.generate_answer("hi", "context")
        if "Error" in test_msg:
             status["services"]["llm_api"] = {"status": "error", "message": test_msg}
        else:
             status["services"]["llm_api"] = {"status": "healthy", "message": "Groq API responding"}
    except Exception as e:
        status["services"]["llm_api"] = {"status": "error", "message": str(e)}

    # 2. Check Vector DB
    try:
        count = collection.count()
        status["services"]["vector_db"] = {"status": "healthy", "message": f"ChromaDB operational. Documents indexed: {count}"}
    except Exception as e:
        status["services"]["vector_db"] = {"status": "error", "message": str(e)}

    # 3. Check Web Scraper (example.com - stable for testing)
    try:
        content = process_url_content("http://example.com")
        if "Website Content" in content and "Example Domain" in content:
            status["services"]["web_scraper"] = {"status": "healthy", "message": "Scraping successful"}
        else:
            status["services"]["web_scraper"] = {"status": "error", "message": "Failed to scrape simple content (Example Domain)"}
    except Exception as e:
        status["services"]["web_scraper"] = {"status": "error", "message": str(e)}
        
    # 4. Check YouTube Scraper (Use a short reliable video ID or just check api import)
    try:
        if YouTubeTranscriptApi:
             status["services"]["youtube_scraper"] = {"status": "healthy", "message": "Library loaded"}
    except Exception as e:
        status["services"]["youtube_scraper"] = {"status": "error", "message": str(e)}

    # 5. Check Wikipedia
    try:
        # Quick search to verify logic
        if wikipedia:
            status["services"]["wikipedia_scraper"] = {"status": "healthy", "message": "Library loaded"}
    except Exception as e:
        status["services"]["wikipedia_scraper"] = {"status": "error", "message": str(e)}

    return status

# STEP 1 — Upload + Store in ChromaDB
@app.post("/upload_pdf")
async def upload_pdf(pdf: UploadFile = File(...), notebook_id: str = Form(None)):
    pdf_bytes = await pdf.read()

    # Extract text
    text = extract_pdf_text(pdf_bytes)
    
    if not text.strip():
        return {
            "message": "PDF uploaded but no text extraction was possible (it might be an image-only PDF).",
            "chunks": 0,
            "filename": pdf.filename
        }

    # Chunking
    splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=100)
    chunks = splitter.split_text(text)

    # Embeddings
    embeddings = embedder.encode(chunks).tolist()

    # Metadata
    metadatas = [{"source": pdf.filename, "notebook_id": notebook_id or "general"} for _ in chunks]

    # Store chunks
    # Create unique IDs for proper ChromaDB indexing
    ids = [f"{pdf.filename}-{i}" for i in range(len(chunks))]
    
    # Check if empty to avoid errors
    if chunks:
        collection.add(documents=chunks, embeddings=embeddings, ids=ids, metadatas=metadatas)

    return {
        "message": "PDF extracted and stored.",
        "chunks": len(chunks),
        "filename": pdf.filename,
        "notebook_id": notebook_id,
        "text": text  # Return full text for frontend display
    }

@app.post("/upload_url")
async def upload_url(req: UrlRequest):
    # 1. Scrape
    print(f"Scraping URL: {req.url}")
    text = process_url_content(req.url)
    
    if not text.strip():
        raise HTTPException(status_code=400, detail="Failed to extract text from URL.")

    # 2. Chunking
    splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=100)
    chunks = splitter.split_text(text)
    
    # 3. Embeddings
    embeddings = embedder.encode(chunks).tolist()
    
    # 4. Store
    filename = req.name or req.url
    ids = [f"{filename}-{i}" for i in range(len(chunks))]
    metadatas = [{"source": filename, "notebook_id": req.notebook_id or "general"} for _ in chunks]
    
    if chunks:
        collection.add(documents=chunks, embeddings=embeddings, ids=ids, metadatas=metadatas)
    
    # 5. Generate Summary (Open Source / Groq)
    is_youtube = "YouTube Video Transcript" in text[:50]
    
    if is_youtube:
        summary_prompt = "The following is a transcript of a YouTube video. Summarize the key concepts, main arguments, and any educational takeaways."
    else:
        summary_prompt = "Summarize the key points of the following web page content."

    summary = rag.generate_answer(summary_prompt, text[:4000]) # Limit context to avoid token limits

    return {
        "message": "URL content processed.",
        "chunks": len(chunks),
        "filename": filename,
        "notebook_id": req.notebook_id,
        "text": text,
        "summary": summary
    }


# STEP 2 — Ask Question (RAG)
@app.post("/ask")
async def ask(question: str = Form(...), filename: Optional[str] = Form(None)): 
    
    # 1. Retrieve Context
    q_embed = embedder.encode([question]).tolist()
    
    # Retrieve best matching chunks
    # Filter by source filename if provided (this ensures we chat about the selected doc)
    query_params = {
        "query_embeddings": q_embed,
        "n_results": 5
    }
    
    if filename:
        query_params["where"] = {"source": filename}
        print(f"Filtering RAG context for file: {filename}")

    results = collection.query(**query_params)

    if not results or not results["documents"] or not results["documents"][0]:
        context = "No specific documents found. Answering based on general knowledge."
        source_preview = "General Knowledge"
    else:
        # Flatten list of documents
        context = " ".join(results["documents"][0])
        source_preview = context[:200] + "..."

    # 2. Generate Answer with Groq
    answer = rag.generate_answer(question, context)

    return {
        "question": question,
        "answer": answer,
        "context_used_preview": source_preview
    }


# STEP 3 — Generate Quiz
@app.post("/generate_quiz")
async def generate_quiz_endpoint(req: QuizRequest):
    # 1. Retrieve Context for the topic
    # We search for the topic itself to find relevant sections in the uploaded books
    q_embed = embedder.encode([req.topic]).tolist()
    
    # Get a larger context for quiz generation implies grabbing more chunks
    results = collection.query(query_embeddings=q_embed, n_results=15)
    
    if not results or not results["documents"] or not results["documents"][0]:
        # Fallback if no documents found: The AI will generate based on its own knowledge of the topic
        context = f"Topic: {req.topic}. No specific uploaded documents found, please generate a quiz based on general academic knowledge of this topic."
    else:
        context = " ".join(results["documents"][0])

    # 2. Call Groq Agent
    quiz_json = rag.generate_quiz(
        topic=req.topic,
        context=context,
        difficulty=req.difficulty,
        num_questions=req.num_questions
    )

    return quiz_json
