# OS Automation Agent

Secure, intelligent OS automation agent that combines LLMs with local tools to safely execute commands, scan for malware, and validate file integrity.

## Features
- Safety guardrails with approval flow for risky commands
- Terminal command execution with timeouts and audit logging
- Malware scanner using hash signatures
- File integrity checker using file headers
- CLI and web interface (Express + Socket.IO)

## Installation
Python 3.10–3.12 is recommended. Python 3.14 may cause LangChain warnings.
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt

cp .env.example .env
mkdir -p data logs
```

## Configuration
Edit `.env` with your API keys and settings:
```
OPENAI_API_KEY=your_api_key_here
LLM_PROVIDER=openai
COMMAND_TIMEOUT=10
MALWARE_DB_PATH=./data/malware_signatures.json
AUDIT_LOG_PATH=./logs/command_audit.log
```

## CLI Usage
```bash
python main.py
```

Single command:
```bash
python main.py --message "List files in the current directory"
```

## Web UI
```bash
npm install
npm run dev
```
Open `http://localhost:3000`.

## Testing
```bash
pytest
```

## Safety Notes
- Destructive commands require approval.
- All command attempts are logged to the audit trail.
- Never bypass guardrails for destructive actions.

## License
MIT
