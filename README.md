# VYBE – UHV AI Chatbot (Uvi)

A local, UHV-focused RAG chatbot using Ollama, FastAPI, vector embeddings and a simple web UI.

## About VYBE

VYBE is a multilingual AI chatbot designed to help students understand Universal Human Values (UHV) through AI-powered question answering and knowledge retrieval.

## Features

- Multilingual interaction
- UHV-focused responses
- Retrieval-Augmented Generation (RAG)
- Ollama local LLM integration
- BGE-M3 multilingual embeddings
- FastAPI backend
- Custom web interface

## 1. Prerequisites

- Python 3.10 or newer
- Ollama installed and running
- VS Code
- Internet connection once to download Python packages and Ollama models

## 2. Download the Ollama models

Open PowerShell or the VS Code terminal and run:

```powershell
ollama pull qwen2.5:3b
ollama pull bge-m3
```

Check that they are installed:

```powershell
ollama list
```

`qwen2.5:3b` is the chat model. `bge-m3` creates multilingual embeddings for English, Tamil, Hindi and Tanglish queries. If your laptop has limited RAM, you can change `CHAT_MODEL` in `backend/main.py` to `qwen2.5:1.5b`.

## 3. Open the project in VS Code

1. Extract the ZIP file.
2. Open VS Code.
3. Select **File → Open Folder**.
4. Choose the `UHV-AI-Chatbot` folder.

## 4. Create a Python virtual environment

Open **Terminal → New Terminal** in VS Code. Make sure the terminal is in the project root.

Windows PowerShell:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation, run:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
pip install -r backend\requirements.txt
```

## 5. Start the backend

```powershell
uvicorn backend.main:app --reload
```

Keep this terminal open.

Backend API documentation: http://127.0.0.1:8000/docs

## 6. Open the chatbot

Open a second VS Code terminal:

```powershell
cd frontend
py -m http.server 5500
```

Open this address in Chrome:

http://127.0.0.1:5500

## 7. Add your own UHV materials

Use the **POST /api/upload** endpoint at http://127.0.0.1:8000/docs.

1. Expand `POST /api/upload`.
2. Click **Try it out**.
3. Choose a searchable PDF, DOCX, TXT or MD file.
4. Click **Execute**.

Or copy materials into `knowledge_base` and use **POST /api/reindex**.

Note: Scanned/image-only PDFs need OCR before their text can be indexed.

## 8. Collaborate using GitHub

Both collaborators should work with the same GitHub repository.

Your friend can push changes:

```powershell
git add .
git commit -m "Updated project"
git push
```

You can receive the latest changes:

```powershell
git pull origin main
```

Each collaborator should create their own `.venv` and install the requirements. Do not commit `.venv`, private documents, API keys or large generated vector stores.

## 9. Project structure

```text
UHV-AI-Chatbot/
├── backend/
│   ├── main.py
│   ├── requirements.txt
│   └── data/
├── frontend/
│   ├── index.html
│   ├── style.css
│   └── app.js
├── knowledge_base/
│   └── uhv_sample_material.txt
├── .gitignore
└── README.md
```

## 10. How the RAG flow works

```text
Student question
      ↓
Multilingual embedding (BGE-M3)
      ↓
Find the closest UHV text chunks
      ↓
Relevance check
      ↓
Send retrieved UHV context + question to Qwen
      ↓
Answer in the selected language
```

## Important project notes

- This is a local prototype, not a production-secured public service.
- The initial knowledge base contains selected UHV topics, not necessarily a complete UHV textbook.
- Test the UHV-only relevance filter with both relevant and unrelated questions.
- Answers are educational interpretations using UHV concepts, not psychological diagnoses.