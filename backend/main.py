
from pathlib import Path
from typing import List, Dict, Any, Optional
import json
import re
import uuid

import requests
import numpy as np

from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from pypdf import PdfReader
from docx import Document


# ==================================================
# PROJECT PATHS AND SETTINGS
# ==================================================

ROOT = Path(__file__).resolve().parents[1]

KB_DIR = ROOT / "knowledge_base"
DATA_DIR = ROOT / "backend" / "data"

KB_DIR.mkdir(parents=True, exist_ok=True)
DATA_DIR.mkdir(parents=True, exist_ok=True)

STORE = DATA_DIR / "vector_store.json"

OLLAMA_URL = "http://localhost:11434"

CHAT_MODEL = "qwen2.5:3b"
EMBED_MODEL = "bge-m3"

TOP_K = 5
MIN_RELEVANCE = 0.30

MAX_UPLOAD_SIZE = 10 * 1024 * 1024
MAX_TRANSLATE_MESSAGES = 100

SUPPORTED_LANGUAGES = [
    "English",
    "Tamil",
    "Tanglish",
    "Hindi"
]

SUPPORTED_STYLES = [
    "Friendly",
    "Calm",
    "Encouraging"
]


# ==================================================
# FASTAPI APPLICATION
# ==================================================

app = FastAPI(
    title="VYBE - UHV Learning Companion",
    description="Personalised multilingual UHV chatbot using local Ollama RAG.",
    version="5.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"]
)

chunks: List[Dict[str, Any]] = []
vectors: List[List[float]] = []


# ==================================================
# REQUEST MODELS
# ==================================================

class ChatRequest(BaseModel):
    # Supports both the new and old frontend field names.
    message: Optional[str] = None
    question: Optional[str] = None

    language: str = "English"

    history: List[Dict[str, str]] = Field(
        default_factory=list
    )

    user_name: str = "Friend"
    buddy_name: str = "Vee"
    avatar: str = "🪔"
    talking_style: str = "Friendly"


class TranslateRequest(BaseModel):
    texts: List[str]
    language: str = "English"


# ==================================================
# LANGUAGE RULES
# ==================================================

LANGUAGE_RULES = {
    "English": (
        "Reply in simple, natural English. "
        "Use clear student-friendly words."
    ),

    "Tamil": (
        "Reply in natural Tamil using Tamil script only. "
        "Use simple everyday Tamil."
    ),

    "Tanglish": (
        "Reply in natural spoken Tanglish using English letters only. "
        "Never use Tamil script. "
        "Write conversational Tamil in English letters."
    ),

    "Hindi": (
        "Reply in natural Hindi using Devanagari script only. "
        "Use simple everyday Hindi."
    )
}


GREETINGS = {
    "English": "Hi! 👋 What would you like to talk about?",

    "Tamil": "வணக்கம்! 👋 என்ன பேசலாம்?",

    "Tanglish": "Vanakkam! 👋 Enna pesalam?",

    "Hindi": "नमस्ते! 👋 बताइए, क्या बात करें?"
}


CASUAL_RESPONSES = {
    "doing": {
        "English": "Just chatting with you! 😄 What are you doing?",
        "Tamil": "உங்களுடன் பேசிக்கொண்டிருக்கிறேன்! 😄 நீங்கள் என்ன செய்கிறீர்கள்?",
        "Tanglish": "Unkooda pesittu irukken! 😄 Nee enna pannura?",
        "Hindi": "बस आपसे बात कर रहा हूँ! 😄 आप क्या कर रहे हैं?"
    },

    "eating": {
        "English": "I'm an AI, so I don't eat! 😄 Have you eaten?",
        "Tamil": "நான் AI என்பதால் சாப்பிட மாட்டேன்! 😄 நீங்கள் சாப்பிட்டீர்களா?",
        "Tanglish": "Naan AI, so saapida maatten! 😄 Nee saaptiya?",
        "Hindi": "मैं AI हूँ, इसलिए खाना नहीं खाता! 😄 आपने खाना खाया?"
    },

    "feeling": {
        "English": "I'm doing great! 😊 How are you?",
        "Tamil": "நான் நன்றாக இருக்கிறேன்! 😊 நீங்கள் எப்படி இருக்கிறீர்கள்?",
        "Tanglish": "Naan super-ah irukken! 😊 Nee eppadi irukka?",
        "Hindi": "मैं बहुत अच्छा हूँ! 😊 आप कैसे हैं?"
    }
}


# ==================================================
# PERSONALISATION RULES
# ==================================================

STYLE_RULES = {
    "Friendly": (
        "Use a friendly, warm and casual conversational tone."
    ),

    "Calm": (
        "Use a calm, gentle and peaceful tone. "
        "Avoid excessive excitement."
    ),

    "Encouraging": (
        "Use a positive and motivating tone. "
        "Encourage the student without overdoing it."
    )
}


# ==================================================
# OLLAMA CONNECTION
# ==================================================

def ollama_post(
    path: str,
    payload: dict,
    timeout: int = 180
):

    try:

        response = requests.post(
            f"{OLLAMA_URL}{path}",
            json=payload,
            timeout=timeout
        )

        response.raise_for_status()

        return response.json()

    except requests.exceptions.ConnectionError:

        raise HTTPException(
            status_code=503,
            detail="Ollama is not running. Open Ollama and try again."
        )

    except requests.exceptions.Timeout:

        raise HTTPException(
            status_code=504,
            detail="Ollama took too long to respond. Please try again."
        )

    except requests.exceptions.RequestException as error:

        detail = (
            error.response.text
            if error.response is not None
            else str(error)
        )

        raise HTTPException(
            status_code=502,
            detail=f"Ollama error: {detail[:300]}"
        )


# ==================================================
# TEXT NORMALIZATION
# ==================================================

def normalize_text(message: str) -> str:

    return re.sub(
        r"\s+",
        " ",
        message.lower()
    ).strip()


def compact_text(message: str) -> str:

    return re.sub(
        r"[^a-z0-9]",
        "",
        message.lower()
    )


# ==================================================
# GREETING DETECTION
# ==================================================

def is_greeting(message: str) -> bool:

    text = normalize_text(message)
    compact = compact_text(message)

    greetings = {
        "hi", "hii", "hiii",
        "hello", "hey", "heyy",
        "hlo", "vanakkam",
        "namaste", "namaskar"
    }

    if compact in greetings:
        return True

    tamil_greetings = [
        "வணக்கம்",
        "ஹாய்",
        "ஹலோ"
    ]

    if text in tamil_greetings:
        return True

    hindi_greetings = [
        "नमस्ते",
        "नमस्कार",
        "हाय",
        "हेलो"
    ]

    return text in hindi_greetings


# ==================================================
# CASUAL CHAT DETECTION
# ==================================================

def get_casual_response(
    message: str,
    language: str
):

    text = normalize_text(message)

    doing_patterns = [
        "enna panra",
        "enna panura",
        "enna pannura",
        "enna pandra",
        "enna panitu iruka",
        "what are you doing",
        "what r u doing",
        "what are u doing",
        "kya kar rahe ho",
        "kya kar rahe"
    ]

    eating_patterns = [
        "saptiya",
        "saaptiya",
        "saptacha",
        "have you eaten",
        "did you eat",
        "have u eaten",
        "khana khaya",
        "khaana khaya"
    ]

    feeling_patterns = [
        "how are you",
        "how r u",
        "how are u",
        "epdi iruka",
        "eppadi iruka",
        "epdi irukke",
        "kaise ho",
        "kaisi ho"
    ]

    if any(p in text for p in doing_patterns):
        return CASUAL_RESPONSES["doing"][language]

    if any(p in text for p in eating_patterns):
        return CASUAL_RESPONSES["eating"][language]

    if any(p in text for p in feeling_patterns):
        return CASUAL_RESPONSES["feeling"][language]

    return None


# ==================================================
# UHV TOPIC DETECTION
# ==================================================

UHV_KEYWORDS = [
    "uhv",
    "universal human values",
    "human values",
    "self exploration",
    "self-exploration",
    "natural acceptance",
    "self awareness",
    "happiness",
    "prosperity",
    "sanskar",
    "sanskara",
    "preconditioning",
    "conditioning",
    "sensation",
    "right understanding",
    "right feeling",
    "relationship",
    "relationships",
    "harmony",
    "coexistence",
    "co-existence",
    "ethical human conduct",
    "human being",
    "activities of self",
    "desire",
    "thought",
    "expectation",
    "trust",
    "respect",
    "affection",
    "care",
    "guidance",
    "gratitude",
    "love",
    "physical facility",
    "body and self",
    "intention",
    "competence",
    "sukham",
    "samadhan",
    "samriddhi",
    "manaviya moolya",
    "sukh",
    "samriddhi",
    "மகிழ்ச்சி",
    "நல்வாழ்வு",
    "மனித மதிப்புகள்",
    "இயல்பான ஏற்றுக்கொள்ளுதல்",
    "சுய ஆய்வு",
    "உறவு",
    "நம்பிக்கை",
    "மரியாதை",
    "வளமை",
    "सुख",
    "समृद्धि",
    "मानवीय मूल्य",
    "विश्वास",
    "सम्मान",
    "सद्भाव"
]


FOLLOW_UP_PATTERNS = [
    "explain more",
    "more detail",
    "give example",
    "example",
    "why",
    "how",
    "continue",
    "explain simply",
    "puriyala",
    "puriyavilla",
    "puriyale",
    "innum explain",
    "konjam detail",
    "simple ah sollu",
    "example sollu",
    "மீண்டும் விளக்கவும்",
    "உதாரணம்",
    "ஏன்",
    "எப்படி",
    "और समझाओ",
    "उदाहरण",
    "क्यों",
    "कैसे"
]


def contains_uhv_keyword(text: str) -> bool:

    normalized = normalize_text(text)

    return any(
        keyword in normalized
        for keyword in UHV_KEYWORDS
    )


def is_uhv_question(
    message: str,
    history: List[Dict[str, str]]
) -> bool:

    text = normalize_text(message)

    if contains_uhv_keyword(text):
        return True

    is_follow_up = (
        len(text.split()) <= 10
        and any(
            pattern in text
            for pattern in FOLLOW_UP_PATTERNS
        )
    )

    if not is_follow_up:
        return False

    previous_text = " ".join(
        item.get("content", "")
        for item in history[-6:]
        if item.get("role") in ["user", "assistant"]
    )

    return contains_uhv_keyword(previous_text)


# ==================================================
# DOCUMENT READING
# ==================================================

def read_document(path: Path) -> str:

    suffix = path.suffix.lower()

    if suffix in [".txt", ".md"]:

        return path.read_text(
            encoding="utf-8",
            errors="ignore"
        )

    if suffix == ".pdf":

        reader = PdfReader(str(path))

        return "\n\n".join(
            page.extract_text() or ""
            for page in reader.pages
        )

    if suffix == ".docx":

        document = Document(str(path))

        return "\n\n".join(
            paragraph.text
            for paragraph in document.paragraphs
            if paragraph.text.strip()
        )

    raise ValueError(
        "Only PDF, DOCX, TXT and MD files are supported."
    )


# ==================================================
# TEXT CHUNKING
# ==================================================

def split_chunks(
    text: str,
    source: str
):

    paragraphs = [
        paragraph.strip()
        for paragraph in re.split(
            r"\n\s*\n",
            text
        )
        if paragraph.strip()
    ]

    result = []
    current = ""

    for paragraph in paragraphs:

        if len(paragraph) > 1100:

            sentences = re.split(
                r"(?<=[.!?।])\s+",
                paragraph
            )

            for sentence in sentences:

                if (
                    len(current) + len(sentence) > 850
                    and current
                ):

                    result.append({
                        "id": str(uuid.uuid4()),
                        "text": current.strip(),
                        "source": source
                    })

                    current = ""

                current += sentence + " "

        elif (
            len(current) + len(paragraph) > 850
            and current
        ):

            result.append({
                "id": str(uuid.uuid4()),
                "text": current.strip(),
                "source": source
            })

            current = paragraph + "\n\n"

        else:

            current += paragraph + "\n\n"

    if current.strip():

        result.append({
            "id": str(uuid.uuid4()),
            "text": current.strip(),
            "source": source
        })

    return result


# ==================================================
# EMBEDDINGS
# ==================================================

def embed_texts(texts: List[str]):

    if not texts:
        return []

    data = ollama_post(
        "/api/embed",
        {
            "model": EMBED_MODEL,
            "input": texts
        }
    )

    embeddings = data.get("embeddings", [])

    if len(embeddings) != len(texts):

        raise HTTPException(
            status_code=502,
            detail="Embedding model returned an unexpected result."
        )

    return embeddings


# ==================================================
# VECTOR STORE
# ==================================================

def save_store(
    new_chunks=None,
    new_vectors=None
):

    data = {
        "chunks": chunks if new_chunks is None else new_chunks,
        "vectors": vectors if new_vectors is None else new_vectors
    }

    temporary_store = STORE.with_suffix(".tmp")

    temporary_store.write_text(
        json.dumps(
            data,
            ensure_ascii=False
        ),
        encoding="utf-8"
    )

    temporary_store.replace(STORE)


def load_or_build():

    global chunks, vectors

    if STORE.exists():

        try:

            data = json.loads(
                STORE.read_text(encoding="utf-8")
            )

            saved_chunks = data.get("chunks", [])
            saved_vectors = data.get("vectors", [])

            if (
                saved_chunks
                and len(saved_chunks) == len(saved_vectors)
            ):

                chunks = saved_chunks
                vectors = saved_vectors

                print(f"Loaded {len(chunks)} UHV chunks.")

                return

        except Exception as error:

            print(f"Could not load vector store: {error}")

    rebuild_knowledge_base()


# ==================================================
# REBUILD KNOWLEDGE BASE HELPER
# ==================================================

def rebuild_knowledge_base():

    global chunks, vectors

    new_chunks = []

    for path in sorted(KB_DIR.iterdir()):

        if (
            path.is_file()
            and path.suffix.lower() in [
                ".txt", ".md", ".pdf", ".docx"
            ]
        ):

            try:

                document_text = read_document(path)

                new_chunks.extend(
                    split_chunks(
                        document_text,
                        path.name
                    )
                )

            except Exception as error:

                print(f"Skipping {path.name}: {error}")

    if not new_chunks:

        raise ValueError(
            "No readable UHV documents found."
        )

    new_vectors = embed_texts([
        chunk["text"]
        for chunk in new_chunks
    ])

    if len(new_vectors) != len(new_chunks):

        raise ValueError(
            "Could not create all document embeddings."
        )

    save_store(
        new_chunks,
        new_vectors
    )

    chunks = new_chunks
    vectors = new_vectors


# ==================================================
# RETRIEVAL
# ==================================================

def cosine_similarity(a, b):

    a = np.asarray(a, dtype=float)
    b = np.asarray(b, dtype=float)

    denominator = (
        np.linalg.norm(a) *
        np.linalg.norm(b)
    )

    if denominator == 0:
        return 0.0

    return float(
        np.dot(a, b) / denominator
    )


def retrieve(question: str):

    if not chunks or not vectors:
        return []

    query_vectors = embed_texts([question])

    query_vector = query_vectors[0]

    scored = []

    for chunk, vector in zip(chunks, vectors):

        score = cosine_similarity(
            query_vector,
            vector
        )

        scored.append((score, chunk))

    scored.sort(
        key=lambda item: item[0],
        reverse=True
    )

    return scored[:TOP_K]


# ==================================================
# STARTUP
# ==================================================

@app.on_event("startup")
def startup():

    try:

        load_or_build()

    except Exception as error:

        print(f"VYBE startup indexing warning: {error}")
        print("Backend started, but indexing needs attention.")


# ==================================================
# HEALTH CHECK
# ==================================================

@app.get("/api/health")
def health():

    try:

        response = requests.get(
            f"{OLLAMA_URL}/api/tags",
            timeout=4
        )

        response.raise_for_status()

        models = [
            model["name"]
            for model in response.json().get("models", [])
        ]

        return {
            "status": "ok",
            "ollama": True,
            "models": models,
            "chat_model": CHAT_MODEL,
            "embedding_model": EMBED_MODEL,
            "indexed_chunks": len(chunks)
        }

    except Exception:

        return {
            "status": "needs_ollama",
            "ollama": False,
            "chat_model": CHAT_MODEL,
            "embedding_model": EMBED_MODEL,
            "indexed_chunks": len(chunks)
        }


# ==================================================
# CHAT GENERATION
# ==================================================

def generate_chat_answer(
    question: str,
    language: str,
    history: List[Dict[str, str]],
    context: str = "",
    is_uhv: bool = False,
    user_name: str = "Friend",
    buddy_name: str = "Vee",
    talking_style: str = "Friendly"
):

    style_rule = STYLE_RULES.get(
        talking_style,
        STYLE_RULES["Friendly"]
    )

    if is_uhv:

        system_prompt = f"""
You are {buddy_name}, the user's AI learning companion in VYBE.

The student's name is {user_name}.

You teach Universal Human Values to college students.

LANGUAGE:
{LANGUAGE_RULES[language]}

PERSONALITY:
{style_rule}

UHV FACTUAL RULES:
- Use ONLY the supplied reference material.
- Never invent definitions, facts or quotations.
- Do not use outside knowledge to fill missing information.
- If the reference does not support the answer, clearly say so.
- If the material is insufficient, do not guess.

ANSWER LENGTH:
- Simple question: 1 short sentence or point.
- Normal explanation: 2 or 3 short numbered points.
- Detailed explanation: up to 5 short numbered points.
- If the student asks for more detail, explain a little more.
- If an example is requested, include a simple real-life example.
- Do not force every answer into five points.

STYLE:
- Friendly and clear.
- Student-friendly language.
- Explain difficult concepts simply.
- Avoid unnecessarily long paragraphs.
"""

    else:

        system_prompt = f"""
You are {buddy_name}, the user's AI chat companion in VYBE.

The user's name is {user_name}.

LANGUAGE:
{LANGUAGE_RULES[language]}

PERSONALITY:
{style_rule}

BEHAVIOUR:
- Talk naturally like a helpful conversation partner.
- Answer the user's actual question.
- Keep simple replies short and sweet.
- Do not force numbered points.
- Do not turn casual conversation into a UHV lesson.
- Do not mention UHV unless the user asks.
- Do not claim to have a human body or personal experiences.
- Be warm, respectful and conversational.
"""

    conversation = [
        {
            "role": "system",
            "content": system_prompt
        }
    ]

    for item in history[-6:]:

        role = item.get("role", "")
        content = item.get("content", "")

        if role in ["user", "assistant"] and content:

            conversation.append({
                "role": role,
                "content": content[:800]
            })

    if is_uhv:

        user_content = (
            "REFERENCE MATERIAL:\n"
            f"{context}\n\n"
            "STUDENT QUESTION:\n"
            f"{question}\n\n"
            "Answer using only the reference material."
        )

    else:

        user_content = question

    conversation.append({
        "role": "user",
        "content": user_content
    })

    result = ollama_post(
        "/api/chat",
        {
            "model": CHAT_MODEL,
            "messages": conversation,
            "stream": False,
            "options": {
                "temperature": 0.2 if is_uhv else 0.6,
                "num_ctx": 4096,
                "num_predict": 450 if is_uhv else 180
            }
        }
    )

    answer = (
        result.get("message", {})
        .get("content", "")
        .strip()
    )

    if not answer:

        return (
            "Sorry, I couldn't prepare a reply. Please try again."
        )

    return answer


# ==================================================
# INSUFFICIENT ANSWERS
# ==================================================

def insufficient_answer(language: str):

    answers = {

        "English": (
            "I couldn't find enough reliable information "
            "in my current UHV reference materials."
        ),

        "Tamil": (
            "எனது தற்போதைய UHV குறிப்புகளில் "
            "போதுமான நம்பகமான தகவல் கிடைக்கவில்லை."
        ),

        "Tanglish": (
            "En current UHV reference materials-la "
            "podhumana reliable information kidaikkala."
        ),

        "Hindi": (
            "मेरी वर्तमान UHV संदर्भ सामग्री में "
            "पर्याप्त विश्वसनीय जानकारी नहीं मिली।"
        )
    }

    return answers[language]


# ==================================================
# CHAT API
# ==================================================

@app.post("/api/chat")
def chat(req: ChatRequest):

    question = (
        req.message or req.question or ""
    ).strip()

    if not question:

        raise HTTPException(
            status_code=400,
            detail="Please enter a question."
        )

    if len(question) > 1500:

        raise HTTPException(
            status_code=400,
            detail="Please keep your question under 1500 characters."
        )

    language = (
        req.language
        if req.language in SUPPORTED_LANGUAGES
        else "English"
    )

    user_name = (req.user_name or "Friend").strip()[:30]
    buddy_name = (req.buddy_name or "Vee").strip()[:20]

    talking_style = (
        req.talking_style
        if req.talking_style in SUPPORTED_STYLES
        else "Friendly"
    )

    # Greeting
    if is_greeting(question):

        answer = GREETINGS[language]

        return {
            "answer": answer,
            "sources": [],
            "grounded": True,
            "mode": "greeting"
        }

    # Casual instant replies
    casual_reply = get_casual_response(
        question,
        language
    )

    if casual_reply:

        return {
            "answer": casual_reply,
            "sources": [],
            "grounded": True,
            "mode": "casual"
        }

    # UHV detection
    uhv_question = is_uhv_question(
        question,
        req.history
    )

    # Normal conversation: no RAG
    if not uhv_question:

        answer = generate_chat_answer(
            question=question,
            language=language,
            history=req.history,
            is_uhv=False,
            user_name=user_name,
            buddy_name=buddy_name,
            talking_style=talking_style
        )

        return {
            "answer": answer,
            "sources": [],
            "grounded": False,
            "mode": "casual"
        }

    # UHV questions: RAG only
    if not chunks or not vectors:

        raise HTTPException(
            status_code=503,
            detail=(
                "The UHV knowledge base is empty. "
                "Add a document and reindex."
            )
        )

    matches = retrieve(question)

    if not matches:

        return {
            "answer": insufficient_answer(language),
            "sources": [],
            "grounded": False,
            "mode": "uhv"
        }

    best_score = matches[0][0]

    if best_score < MIN_RELEVANCE:

        return {
            "answer": insufficient_answer(language),
            "sources": [],
            "grounded": False,
            "mode": "uhv"
        }

    selected_matches = [
        (score, chunk)
        for score, chunk in matches
        if score >= max(
            MIN_RELEVANCE,
            best_score - 0.12
        )
    ]

    context = "\n\n".join(
        f"[Source: {chunk['source']}]\n{chunk['text']}"
        for score, chunk in selected_matches
    )

    answer = generate_chat_answer(
        question=question,
        language=language,
        history=req.history,
        context=context,
        is_uhv=True,
        user_name=user_name,
        buddy_name=buddy_name,
        talking_style=talking_style
    )

    sources = list(dict.fromkeys(
        chunk["source"]
        for score, chunk in selected_matches
    ))

    return {
        "answer": answer,
        "sources": sources,
        "grounded": True,
        "mode": "uhv"
    }


# ==================================================
# TRANSLATE EXISTING CHAT MESSAGES
# ==================================================

@app.post("/api/translate")
def translate_messages(req: TranslateRequest):

    if req.language not in SUPPORTED_LANGUAGES:

        raise HTTPException(
            status_code=400,
            detail="Unsupported language."
        )

    if len(req.texts) > MAX_TRANSLATE_MESSAGES:

        raise HTTPException(
            status_code=400,
            detail=(
                f"Maximum {MAX_TRANSLATE_MESSAGES} "
                "messages can be translated at once."
            )
        )

    if not req.texts:

        return {
            "translations": []
        }

    if any(
        not isinstance(text, str) or len(text) > 3000
        for text in req.texts
    ):

        raise HTTPException(
            status_code=400,
            detail="A message is invalid or too long to translate."
        )

    prompt = f"""
You are a professional multilingual translator for VYBE.

Translate every message below into {req.language}.

LANGUAGE REQUIREMENT:
{LANGUAGE_RULES[req.language]}

RULES:
- Preserve original meaning and tone.
- Keep VYBE unchanged.
- Preserve emojis and numbers.
- Preserve technical terms where appropriate.
- Do not answer the messages.
- Do not add explanations.
- Translate every message separately.
- Keep exactly the same order and number of messages.

Return ONLY a JSON object:

{{
  "translations": [
    "translated message 1",
    "translated message 2"
  ]
}}

MESSAGES:
{json.dumps(req.texts, ensure_ascii=False)}
"""

    result = ollama_post(
        "/api/chat",
        {
            "model": CHAT_MODEL,
            "messages": [
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            "stream": False,
            "format": "json",
            "options": {
                "temperature": 0.1,
                "num_predict": 3000
            }
        },
        timeout=180
    )

    content = (
        result.get("message", {})
        .get("content", "")
        .strip()
    )

    try:

        parsed = json.loads(content)

        translated = (
            parsed.get("translations")
            if isinstance(parsed, dict)
            else parsed
        )

        if (
            not isinstance(translated, list)
            or len(translated) != len(req.texts)
            or not all(
                isinstance(item, str)
                for item in translated
            )
        ):

            raise ValueError("Invalid translation format.")

        return {
            "translations": translated
        }

    except (json.JSONDecodeError, ValueError):

        raise HTTPException(
            status_code=502,
            detail=(
                "The AI returned an invalid translation. "
                "Please try again."
            )
        )


# ==================================================
# UPLOAD UHV DOCUMENTS
# ==================================================

@app.post("/api/upload")
async def upload_document(
    file: UploadFile = File(...)
):

    global chunks, vectors

    if not file.filename:

        raise HTTPException(
            status_code=400,
            detail="Please select a file."
        )

    allowed = {
        ".pdf",
        ".docx",
        ".txt",
        ".md"
    }

    original_name = Path(file.filename).name
    suffix = Path(original_name).suffix.lower()

    if suffix not in allowed:

        raise HTTPException(
            status_code=400,
            detail="Upload a PDF, DOCX, TXT or MD file."
        )

    content = await file.read()

    if not content:

        raise HTTPException(
            status_code=400,
            detail="The uploaded file is empty."
        )

    if len(content) > MAX_UPLOAD_SIZE:

        raise HTTPException(
            status_code=413,
            detail="File size must be 10 MB or less."
        )

    safe_name = re.sub(
        r"[^A-Za-z0-9._-]",
        "_",
        original_name
    )

    path = KB_DIR / safe_name

    previous_content = (
        path.read_bytes()
        if path.exists()
        else None
    )

    try:

        path.write_bytes(content)

        document_text = read_document(path)

        new_chunks = split_chunks(
            document_text,
            safe_name
        )

        if not new_chunks:

            raise ValueError(
                "No readable text found. Scanned PDFs need OCR."
            )

        new_vectors = embed_texts([
            chunk["text"]
            for chunk in new_chunks
        ])

        if len(new_vectors) != len(new_chunks):

            raise ValueError(
                "Could not create all document embeddings."
            )

        # Remove old chunks belonging to this same file.
        retained = [
            (chunk, vector)
            for chunk, vector in zip(chunks, vectors)
            if chunk.get("source") != safe_name
        ]

        updated_chunks = [
            item[0] for item in retained
        ] + new_chunks

        updated_vectors = [
            item[1] for item in retained
        ] + new_vectors

        save_store(
            updated_chunks,
            updated_vectors
        )

        chunks = updated_chunks
        vectors = updated_vectors

        return {
            "message": f"Added {safe_name} to VYBE.",
            "chunks_added": len(new_chunks),
            "indexed_chunks": len(chunks)
        }

    except Exception as error:

        if previous_content is not None:

            path.write_bytes(previous_content)

        else:

            path.unlink(missing_ok=True)

        if isinstance(error, HTTPException):
            raise error

        raise HTTPException(
            status_code=422,
            detail=f"Could not index this document: {str(error)}"
        )


# ==================================================
# REBUILD KNOWLEDGE BASE
# ==================================================

@app.post("/api/reindex")
def reindex():

    try:

        rebuild_knowledge_base()

        return {
            "message": "VYBE knowledge base rebuilt successfully.",
            "indexed_chunks": len(chunks)
        }

    except Exception as error:

        if isinstance(error, HTTPException):
            raise error

        raise HTTPException(
            status_code=500,
            detail=f"Reindex failed: {str(error)}"
        )

# ==================================================
# VYBE SPEED + SHORT ANSWER OPTIMIZATION
# ADD THIS BLOCK AT THE END OF main.py
# ==================================================

# Reuse HTTP connections for faster Ollama requests
_ollama_session = requests.Session()

_original_ollama_post = ollama_post


def optimized_ollama_post(
    path: str,
    payload: dict,
    timeout: int = 180
):
    payload = dict(payload)

    if path == "/api/chat":

        payload["keep_alive"] = "10m"

        messages = [
            dict(message)
            for message in payload.get("messages", [])
        ]

        is_uhv = any(
            "UHV FACTUAL RULES" in message.get("content", "")
            for message in messages
            if message.get("role") == "system"
        )

        # Add concise-answer instructions without changing
        # the original system prompt.
        for message in messages:
            if message.get("role") == "system":
                message["content"] += """

ADDITIONAL RESPONSE RULES:
- Answer exactly what the user asks.
- Keep answers short and direct by default.
- Simple questions: 1-2 sentences.
- Normal questions: maximum 3 short points.
- Give detailed explanations only when requested.
- Avoid repeating information.
- Avoid unnecessary introductions and conclusions.
- Use simple student-friendly language.
- Follow the selected language strictly.
- For UHV, use only supplied reference material.
"""

        payload["messages"] = messages

        options = dict(payload.get("options", {}))

        # Reduce unnecessary token generation.
        if payload.get("format") != "json":
            options["num_predict"] = min(
                options.get("num_predict", 180),
                220 if is_uhv else 140
            )

        payload["options"] = options

    try:
        response = _ollama_session.post(
            f"{OLLAMA_URL}{path}",
            json=payload,
            timeout=timeout
        )

        response.raise_for_status()

        return response.json()

    except requests.exceptions.ConnectionError:
        raise HTTPException(
            status_code=503,
            detail="Ollama is not running. Open Ollama and try again."
        )

    except requests.exceptions.Timeout:
        raise HTTPException(
            status_code=504,
            detail="Ollama took too long to respond. Please try again."
        )

    except requests.exceptions.RequestException as error:
        detail = (
            error.response.text
            if error.response is not None
            else str(error)
        )

        raise HTTPException(
            status_code=502,
            detail=f"Ollama error: {detail[:300]}"
        )


# Use optimized Ollama connection throughout the application
ollama_post = optimized_ollama_post
