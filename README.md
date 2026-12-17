# UHV AI Chatbot — Uvi

A local, UHV-focused RAG chatbot using Ollama, FastAPI, vector embeddings and a simple web UI.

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

Open **Terminal → New Terminal** in VS Code. Make sure the terminal is in the project root (`UHV-AI-Chatbot`).

Windows PowerShell:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation, run this once in that terminal:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
pip install -r backend\requirements.txt
```

## 5. Start the backend

In the same terminal, run:

```powershell
uvicorn backend.main:app --reload
```

Keep this terminal open. On the first run, the app embeds the supplied UHV material. This may take a little time. You should see a message such as `Indexed ... UHV chunks.`

Backend API documentation: http://127.0.0.1:8000/docs

## 6. Open the chatbot

Open a second VS Code terminal (keep the backend terminal running):

```powershell
cd frontend
py -m http.server 5500
```

Open this address in Chrome:

http://127.0.0.1:5500

You now have the UHV chatbot running locally.

## 7. Add your own UHV materials

Use the **POST /api/upload** endpoint at http://127.0.0.1:8000/docs.

1. Expand `POST /api/upload`.
2. Click **Try it out**.
3. Choose a searchable PDF, DOCX, TXT or MD file.
4. Click **Execute**.

Or copy text/PDF/DOCX files into `knowledge_base`, then call **POST /api/reindex** in `/docs` to rebuild the index.

Note: scanned/image-only PDFs need OCR before their text can be indexed. Use trusted UHV course materials and make sure you have permission to use them.

## 8. Collaborate with your friend using GitHub

Create a new GitHub repository, then in the VS Code terminal at the project root:

```powershell
git init
git add .
git commit -m "Initial UHV RAG chatbot"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/YOUR-REPOSITORY.git
git push -u origin main
```

Your friend can clone it:

```powershell
git clone https://github.com/YOUR-USERNAME/YOUR-REPOSITORY.git
```

Both of you should create your own `.venv` and install requirements. Do **not** commit `.venv`, private documents, API keys, or large generated vector stores. This project runs on each person's computer; GitHub shares the code, not your Ollama installation or running local model.

## 9. Project structure

```text
UHV-AI-Chatbot/
├── backend/
│   ├── main.py              # FastAPI, RAG, Ollama calls and upload API
│   ├── requirements.txt
│   └── data/                # generated vector index (ignored by Git)
├── frontend/
│   ├── index.html           # chatbot screen
│   ├── style.css            # responsive UI and themes
│   └── app.js               # chat, language, voice and theme controls
├── knowledge_base/
│   └── uhv_sample_material.txt
├── .gitignore
└── README.md
```

## 10. Troubleshooting

- **Ollama is not running:** open the Ollama desktop app, then try `ollama list`.
- **Model not found:** run the two `ollama pull` commands above.
- **PowerShell says `uvicorn` is not recognized:** activate `.venv` and run `python -m uvicorn backend.main:app --reload`.
- **Port 8000 is busy:** use `python -m uvicorn backend.main:app --reload --port 8001`, then change `API` in `frontend/app.js` to `http://127.0.0.1:8001`.
- **First launch is slow:** embedding all knowledge chunks takes time. Wait for the `Indexed ...` message.
- **Answers are too restrictive:** add more relevant UHV source material. Do not lower the relevance threshold blindly; that can cause unrelated questions to be answered.
- **Tamil/Tanglish retrieval quality:** BGE-M3 is multilingual, but retrieval still depends on the quality and language coverage of your notes. Add Tamil/Hindi explanations or a glossary to the knowledge base if needed.

## How the RAG flow works

```text
Student question
      ↓
Multilingual embedding (BGE-M3)
      ↓
Find the closest UHV text chunks
      ↓
Relevance check (reject unrelated questions)
      ↓
Send retrieved UHV context + question to Qwen
      ↓
Answer in the selected language
```

## Important project notes

- This is a local prototype, not a production-secured public service.
- The initial knowledge base is extracted from the sample HTML you supplied. It is not a complete UHV textbook; the supplied file's knowledge text covers selected topics and chapters.
- The UHV-only filter is a practical relevance gate, not a perfect classifier. Test it with both relevant and unrelated questions.
- Personality and behaviour answers are educational interpretations using UHV concepts, not psychological diagnoses.
