---
name: plania-tools
description: PlanIA business plan tools - OCR, PDF/Word extraction, financial sentiment analysis, audio transcription, and web research for Mexican business plans.
---

# PlanIA Tools Skill

Use this skill when helping users with PlanIA business planning tasks. This system runs locally with no external API keys required.

## Available Services

All services run as Docker containers on the local network.

### 1. Document Extraction (PDF, DOCX, XLSX)
Extract text from business documents uploaded by the user.

```bash
# Extract text from a PDF, Word, or Excel file
curl -X POST http://localhost:3002/api/extract-document \
  -F "file=@document.pdf"
```

**Supported formats:** `.pdf`, `.docx`, `.doc`, `.xlsx`, `.xls`
**Returns:** Full extracted text, page count, and character count.

### 2. OCR (Image to Text)
Extract text from scanned documents or photos of business forms.

```bash
# OCR an image file
curl -X POST http://localhost:3002/api/agent/ocr-upload \
  -F "file=@scan.jpg"
```

**Supported formats:** `.jpg`, `.jpeg`, `.png`, `.tiff`, `.bmp`
**Returns:** Raw OCR text and mapped business plan fields.

### 3. Financial Sentiment Analysis (FinBERT)
Analyze the financial sentiment of news articles, market reports, or business descriptions.

```bash
curl -X POST http://localhost:3002/api/analyze-sentiment \
  -H "Content-Type: application/json" \
  -d '{"texts": ["Las ventas aumentaron un 15% en el último trimestre", "La empresa enfrenta una deuda creciente"]}'
```

**Returns:** For each text: `positive`, `negative`, or `neutral` label with confidence score.
**Use cases:** Analyze competitor news, evaluate market conditions, assess business plan language.

### 4. Audio/Video Transcription (Whisper)
Transcribe audio/video files to text using local Whisper model.

```bash
curl -X POST http://localhost:9000/asr \
  -F "audio_file=@interview.mp3" \
  -F "output=json"
```

**Supported formats:** `.mp3`, `.wav`, `.m4a`, `.ogg`, `.flac`, `.mp4`, `.webm`
**Returns:** Transcribed text with timestamps.

### 5. AI Chat & Analysis
Send prompts to the local AI model (Qwen3 30B via Ollama).

```bash
curl -X POST http://localhost:3002/api/generate \
  -H "Content-Type: application/json" \
  -d '{"prompt": "Analiza este plan de negocios...", "stream": false}'
```

### 6. Web Search (via Moltbot)
Search the web for market data, competitor info, and industry trends.

```bash
curl -X POST http://localhost:8085/search \
  -H "Content-Type: application/json" \
  -d '{"query": "precio promedio renta local comercial CDMX 2026"}'
```

## Architecture

```
Ollama (localhost:11434) ← Qwen3 30B (Master Model)
        │
        ▼
┌──────────────────┐
│ API Gateway :3002 │ ← Central Hub
│  /api/generate    │
│  /api/chat        │
│  /api/ocr-upload  │
│  /api/extract-doc │
│  /api/sentiment   │
└──────────────────┘
        │
   ┌────┼────┬────────┐
   ▼    ▼    ▼        ▼
Moltbot Whisper PlanIA-Python
:8085   :9000   (FinBERT+OCR)
```

## Guidelines
- Always respond in **Spanish (México)** unless the user explicitly asks for English.
- Use **real project data** when available for analysis.
- When analyzing financial viability, use FinBERT for objective sentiment scoring.
- For market research, always include sources with URLs.
- When processing uploaded documents, extract ALL text and present a structured summary.
