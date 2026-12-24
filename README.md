<div align="center">

# 🧭 Roam Local AI

**A travel brand landing page you can edit by asking, powered by a local model.**

![React](https://img.shields.io/badge/React-20232A?style=for-the-badge&logo=react&logoColor=61DAFB)
![Vite](https://img.shields.io/badge/Vite-646CFF?style=for-the-badge&logo=vite&logoColor=white)
![Tailwind CSS](https://img.shields.io/badge/Tailwind_CSS-06B6D4?style=for-the-badge&logo=tailwindcss&logoColor=white)
![Python](https://img.shields.io/badge/Python_3-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Ollama](https://img.shields.io/badge/Ollama-Llama_3.2-000000?style=for-the-badge&logo=ollama&logoColor=white)

[Features](#-features) • [How it works](#%EF%B8%8F-how-the-agent-works) • [Setup](#-setup) • [Run](#%EF%B8%8F-run)

</div>

---

## 📖 Overview

Roam Local AI is a React landing page for a fictional travel brand, paired with a Python terminal agent. The agent uses Ollama (Llama 3.2) to create, update and delete website source files from natural-language requests.

## ✨ Features

| | Feature | Description |
|---|---|---|
| 🌐 | **Modern website** | Built with React, Vite and Tailwind CSS |
| 🤖 | **Local AI agent** | Python terminal agent powered by a local Ollama model |
| 🧩 | **Component editing** | Create, update and delete React components |
| 👀 | **Human approval** | Review proposed code changes before they are applied |
| 🛟 | **Safe rollback** | Existing files are backed up and restored if the production build fails |

## ⚙️ How the agent works

```mermaid
flowchart TD
    A([💬 You describe a website change]) --> B[Scan website/src]
    B --> C[Build a source-file inventory]
    C --> D["Select file operations<br/>(direct component matching or Ollama)"]
    D --> E[Generate code for files to create or update]
    E --> F[Validate paths and component relationships]
    F --> G{{👀 Show proposed changes for approval}}
    G -->|Approved| H[Back up existing files and apply changes]
    H --> I{npm run build}
    I -->|Success| J([✅ Keep changes: updated site])
    I -->|Failure| K([↩️ Roll back: original site restored])
```

## 📋 Requirements

- [Node.js](https://nodejs.org/) and npm
- [Python 3](https://www.python.org/)
- [Ollama](https://ollama.com/)

## 🚀 Setup

### 1. Pull the model

```bash
ollama pull llama3.2:3b
```

### 2. Install website dependencies

```bash
cd website
npm install
cd ..
```

### 3. Set up the Python environment

```bash
python -m venv .venv
source .venv/bin/activate     # macOS/Linux
# .venv\Scripts\activate      # Windows
pip install -r requirements.txt
```

## ▶️ Run

> [!IMPORTANT]
> Make sure Ollama is running and the `llama3.2:3b` model is available before using the agent.

**Terminal 1: start the website**

```bash
cd website
npm run dev
```

The site is typically available at <http://localhost:5173/>.

**Terminal 2: start the AI agent** (from the project root)

```bash
python agent/main.py
```
