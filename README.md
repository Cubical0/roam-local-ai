Roam Local AI
A React landing page for a fictional travel brand, together with a Python terminal agent that uses Ollama (Llama 3.2) to create, update, and delete website source files from natural-language requests.
Features
- React, Vite, and Tailwind CSS website.
- Python terminal-based AI change agent powered by a local Ollama model.
- Create, update, and delete React components.
- Review proposed code changes and approve them before applying.
- Back up existing files, run a production build, and roll back if the build fails.
How the agent works
User describes a website change
              ↓
Python agent scans website/src
              ↓
Builds a source-file inventory
              ↓
Selects the required file operations
(direct component matching or Ollama)
              ↓
Generates code for files to create/update
              ↓
Validates paths and component relationships
              ↓
Shows the proposed changes for approval
              ↓
Backs up existing files and applies changes
              ↓
Runs: npm run build
          ↙         ↘
      Success       Failure
         ↓             ↓
   Keep changes    Roll back changes
         ↓             ↓
   Updated site    Original site restored
Requirements
- Node.js and npm
- Python 3
- Ollama
Setup
Pull the model:
ollama pull llama3.2:3b
Install website dependencies:
cd website
npm install
cd ..
Create and activate a Python virtual environment, then install dependencies:
python -m venv .venv
source .venv/bin/activate  # macOS/Linux
pip install -r requirements.txt
Run
Start the website in one terminal:
cd website
npm run dev
Start the AI agent from the project root in another terminal:
python agent/main.py
Make sure Ollama is running and the llama3.2:3b model is available before using the agent. The website is typically available at http://localhost:5173/.