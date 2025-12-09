# 🎓 Smart Study Hub

**Smart Study Hub** is an AI-powered study companion that helps students organize their learning materials, generate quizzes, and get instant answers from their documents using advanced RAG (Retrieval-Augmented Generation) technology.

![Smart Study Hub](https://img.shields.io/badge/Next.js-15-black?style=for-the-badge&logo=next.js)
![FastAPI](https://img.shields.io/badge/FastAPI-0.100+-009688?style=for-the-badge&logo=fastapi)
![Python](https://img.shields.io/badge/Python-3.9+-3776AB?style=for-the-badge&logo=python)
![TypeScript](https://img.shields.io/badge/TypeScript-5.0+-3178C6?style=for-the-badge&logo=typescript)

---

## ✨ Features

### 📚 Document Management
- **Multi-format Support**: Upload PDFs, PowerPoint presentations, Word documents, and text files
- **Web Content Integration**: Add websites, YouTube videos, and Wikipedia articles
- **Smart Organization**: Create notebooks by subject with automatic progress tracking
- **Real-time Processing**: Documents are indexed instantly for AI-powered search

### 🤖 AI-Powered Learning
- **Intelligent Chat**: Ask questions and get answers sourced directly from your documents
- **Context-Aware Responses**: AI cites specific pages and snippets from your materials
- **Follow-up Suggestions**: Get smart follow-up questions to deepen understanding
- **Multi-document Search**: Query across all your study materials simultaneously

### 🧠 Quiz Generation
- **Auto-Generated Quizzes**: Create quizzes from any topic or document
- **Difficulty Levels**: Choose from Easy, Medium, or Hard difficulty
- **Multiple Question Types**: MCQ and True/False questions
- **Instant Feedback**: Get explanations for correct answers
- **Focused Review**: Generate targeted quizzes for topics you struggled with

### � Progress Tracking
- **Study Streaks**: Track daily study consistency
- **Performance Analytics**: Monitor quiz scores and accuracy over time
- **Skill Levels**: Track proficiency in different subjects
- **Weekly Activity**: Visualize study time across the week
- **Achievement System**: Unlock badges as you progress

### 🎨 Modern UI/UX
- **Dark/Light Themes**: Beautiful color schemes optimized for studying
- **Responsive Design**: Works seamlessly on desktop, tablet, and mobile
- **Intuitive Navigation**: Easy-to-use interface with keyboard shortcuts
- **Real-time Updates**: Instant feedback and live progress indicators

---

## 🚀 Quick Start

### Prerequisites

Before you begin, ensure you have the following installed:
- **Node.js** (v18 or higher) - [Download](https://nodejs.org/)
- **Python** (v3.9 or higher) - [Download](https://www.python.org/)
- **Git** - [Download](https://git-scm.com/)

### Required API Keys

You'll need a **Groq API Key** for AI functionality:

1. Go to [Groq Console](https://console.groq.com/)
2. Sign up or log in
3. Navigate to **API Keys**
4. Click **"Create API Key"**
5. Copy your key (it starts with `gsk_...`)

---

## 📦 Installation

### 1. Clone the Repository

```bash
git clone https://github.com/Velan005/Smart_Hub.git
cd Smart_Hub
```

### 2. Backend Setup

```bash
# Navigate to backend directory
cd backend

# Create virtual environment (recommended)
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Create .env file
# Copy the example below and add your Groq API key
```

**Create `backend/.env` file:**
```env
GROQ_API_KEY=gsk_your_actual_groq_api_key_here
```

### 3. Frontend Setup

```bash
# Open a new terminal and navigate to frontend directory
cd frontend

# Install dependencies
npm install
```

---

## 🎯 Running the Application

### Start Backend Server

```bash
# In the backend directory (with virtual environment activated)
cd backend
python -m uvicorn app.main:app --reload
```

The backend will run on **http://127.0.0.1:8000**

### Start Frontend Development Server

```bash
# In a new terminal, navigate to frontend directory
cd frontend
npm run dev
```

The frontend will run on **http://localhost:3000**

### Access the Application

1. Open your browser and go to **http://localhost:3000**
2. Sign in with any email and password (demo mode)
3. Start creating notebooks and uploading documents!

---

## 🛠️ Technology Stack

### Frontend
- **Next.js 15** - React framework with App Router
- **TypeScript** - Type-safe development
- **Tailwind CSS** - Utility-first styling
- **shadcn/ui** - Beautiful component library
- **Zustand** - State management
- **Lucide Icons** - Modern icon set

### Backend
- **FastAPI** - High-performance Python web framework
- **LangChain** - LLM orchestration framework
- **ChromaDB** - Vector database for embeddings
- **Groq API** - Ultra-fast LLM inference (Llama 3.3 70B)
- **Sentence Transformers** - Document embeddings
- **BeautifulSoup4** - Web scraping
- **PyPDF2** - PDF text extraction
- **youtube-transcript-api** - YouTube caption extraction
- **Wikipedia API** - Wikipedia content fetching

---

## 📁 Project Structure

```
Smart_Hub/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI application & endpoints
│   │   └── rag_core.py          # RAG engine & AI logic
│   ├── requirements.txt         # Python dependencies
│   └── .env                     # Environment variables (create this)
│
├── frontend/
│   ├── app/                     # Next.js App Router pages
│   │   ├── dashboard/           # Main dashboard
│   │   ├── notebook/[id]/       # Notebook workspace
│   │   ├── quiz/[id]/           # Quiz interface
│   │   ├── settings/            # User settings
│   │   └── status/              # System health check
│   ├── components/              # React components
│   │   ├── ui/                  # shadcn/ui components
│   │   ├── app-header.tsx       # Navigation header
│   │   ├── chat-panel.tsx       # AI chat interface
│   │   ├── documents-panel.tsx  # Document management
│   │   └── document-viewer.tsx  # Document display
│   ├── lib/
│   │   ├── api.ts               # API client functions
│   │   ├── store.ts             # Zustand state management
│   │   └── types.ts             # TypeScript interfaces
│   └── package.json             # Node dependencies
│
└── README.md                    # This file
```

---

## 🔑 Environment Variables

### Backend (.env)

```env
# Required: Groq API Key for AI functionality
GROQ_API_KEY=gsk_your_groq_api_key_here
```

### Frontend (Optional)

Create `frontend/.env.local` if you need to customize the API URL:

```env
NEXT_PUBLIC_API_URL=http://127.0.0.1:8000
```

---

## 📖 Usage Guide

### Creating a Notebook
1. Click **"+ New Notebook"** on the dashboard
2. Enter a title and subject
3. Optionally set an exam date
4. Click **"Create"**

### Adding Documents
1. Open a notebook
2. Use the **Documents Panel** on the left
3. Choose from:
   - **Upload Files**: PDF, PPT, DOCX, TXT
   - **Website**: Paste any URL
   - **YouTube**: Paste video URL (auto-extracts transcript)
   - **Wikipedia**: Enter a topic or keyword

### Chatting with AI
1. Select a document from the panel
2. Type your question in the chat
3. AI will answer using content from your documents
4. Click on sources to see exact references

### Generating Quizzes
1. Click **"Generate Quiz"** in a notebook
2. Choose difficulty and number of questions
3. Optionally specify a topic (or leave blank for full notebook)
4. Take the quiz and get instant feedback
5. Review wrong answers and generate focused review quizzes

### Tracking Progress
- View your study streak on the dashboard
- Check the **Infographics** page for detailed analytics
- Monitor skill levels by subject
- Track monthly goals

---

## 🔧 API Endpoints

### Health Check
```
GET /health_check
```
Returns status of all services (Groq API, ChromaDB, Web Scraper, etc.)

### Document Processing
```
POST /upload_pdf
POST /process_url
```

### AI Chat
```
POST /rag_query
```

### Quiz Generation
```
POST /generate_quiz
```

---

## 🐛 Troubleshooting

### Backend Issues

**Error: "GROQ_API_KEY not found"**
- Make sure you created the `.env` file in the `backend/` directory
- Verify your API key is correct and starts with `gsk_`

**Error: "Module not found"**
- Ensure virtual environment is activated
- Run `pip install -r requirements.txt` again

**Port 8000 already in use**
- Change the port: `uvicorn app.main:app --reload --port 8001`

### Frontend Issues

**Error: "Cannot connect to backend"**
- Ensure backend is running on port 8000
- Check `NEXT_PUBLIC_API_URL` in `.env.local`

**Build errors**
- Delete `node_modules` and `.next` folders
- Run `npm install` again
- Clear npm cache: `npm cache clean --force`

---

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

---

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

---

## 🙏 Acknowledgments

- **Groq** for ultra-fast LLM inference
- **LangChain** for RAG framework
- **shadcn/ui** for beautiful components
- **Vercel** for Next.js framework

---

## 📞 Support

If you encounter any issues or have questions:
- Open an issue on GitHub
- Check the [System Status](http://localhost:3000/status) page when running locally

---

## 🌟 Star History

If you find this project helpful, please consider giving it a ⭐ on GitHub!

---

**Built with ❤️ for students everywhere**
