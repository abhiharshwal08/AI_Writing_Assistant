# AI Writing Assistant (Gemini)

A Python CLI app with prompt templates for **blog posts, emails, code explanations, and social media posts**, plus temperature controls and output formatting.

## Setup

1. Get a free API key at https://aistudio.google.com/apikey
2. Install dependencies:
   ```
   python -m venv venv
   source venv/bin/activate        # Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```
3. Copy `.env.example` to `.env` and paste your key:
   ```
   GEMINI_API_KEY=your_real_key
   ```
   Never commit `.env` to git.

## Usage

```
python app.py                                        # interactive menu
python app.py --template email --temperature precise --format plain
python app.py --template blog --temperature 0.8 --save post.md
python app.py --template social --temperature creative
python app.py --template code --format markdown
```

## Options

| Flag | Meaning |
|------|---------|
| `--template` | `blog`, `email`, `code`, `social` |
| `--temperature` | `0.0`-`2.0`, or `precise` (0.1), `balanced` (0.6), `creative` (1.0), `wild` (1.5). Defaults per template. |
| `--format` | `markdown`, `plain`, `html`, `json` |
| `--max-tokens` | Output length cap (default 2048) |
| `--model` | Override the Gemini model |
| `--save FILE` | Write output to a file |

## Project layout

- `templates.py` - prompt templates, temperature presets, output formats
- `assistant.py` - `WritingAssistant` class (prompt building + Gemini call + cleanup)
- `app.py` - command-line interface

## Adding a new template

Add an entry to `TEMPLATES` in `templates.py` with `system`, `fields`, `prompt` (using `{field}` placeholders), and `default_temperature`. It appears in the menu automatically.
