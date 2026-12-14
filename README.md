 # Merchant Triage

A tool for reviewing and prioritizing merchant issues.

## Setup

Run in PowerShell:

```powershell
winget install --id Git.Git -e
winget install --id astral-sh.uv -e
winget install --id Microsoft.VisualStudioCode -e
```

Restart Windows Terminal, then verify the tools:

```powershell
git --version
uv --version
code --version
uv python install 3.12
```

Configure Git:

```powershell
git config --global user.name "Aditya Sharma"
git config --global user.email "you@example.com"
git config --global init.defaultBranch main
```

Create the project outside OneDrive:

```powershell
mkdir $HOME\code
cd $HOME\code
uv init merchant-triage --python 3.12
cd merchant-triage
uv add google-genai pydantic python-dotenv
code .
```

In VS Code, install the Microsoft Python extension and select the interpreter containing `.venv`.

## Gemini configuration

1. Create an API key at [Google AI Studio](https://aistudio.google.com).
2. Note the exact Flash-Lite or Flash model ID.
3. Create `.env` in the project root:

```text
GEMINI_API_KEY=your-key-here
MODEL=your-model-id-here
```

Keep the real API key out of source control. Add `.env` to `.gitignore`, and optionally commit `.env.example`:

```text
GEMINI_API_KEY=your-key-here
MODEL=your-model-id-here
```

Verify the secret is ignored:

```powershell
git check-ignore -v .env
```

## Experiment: free-form JSON

| Run | Parsed? | Shape | Merchant ID key | Amount | Urgency |
|---|---|---|---|---|---|
| 1 | ✅ | nested | `mid` | `"Rs 45,000"` (text) | `high` |
  2	  ❌   fences	flat	mid	"Rs 45,000" (text)	high
  3	  ✅	  nested	merchant_id	45000 (number), key amount_rs	high
  4	  ❌   fences	flat	merchant_id	45000 (number)	priority: urgent
  5	  ✅	  nested	merchant_id	"Rs 45,000" (text)	high
