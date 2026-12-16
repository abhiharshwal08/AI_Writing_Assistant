"""Prompt templates for each writing mode.

Each template has:
- system:  the role/behaviour instructions sent as the system prompt
- fields:  the inputs the user must supply (name -> help text)
- prompt:  the user prompt, filled in with those fields
- default_temperature: a sensible starting creativity level
"""

TEMPLATES = {
    "blog": {
        "description": "Write a full blog post",
        "system": (
            "You are an experienced blog writer. You write engaging, well-structured "
            "posts with a strong hook, clear headings, short paragraphs, concrete "
            "examples, and a closing call to action. Never invent statistics."
        ),
        "fields": {
            "topic": "What is the blog post about?",
            "audience": "Who is the target reader?",
            "tone": "Tone (e.g. friendly, professional, witty)",
            "length": "Approximate length in words (e.g. 600)",
        },
        "prompt": (
            "Write a blog post.\n"
            "Topic: {topic}\n"
            "Target audience: {audience}\n"
            "Tone: {tone}\n"
            "Length: about {length} words\n"
            "Include a catchy title, an introduction, 3-5 sections with headings, "
            "and a conclusion."
        ),
        "default_temperature": 0.9,
    },
    "email": {
        "description": "Draft a clear, well-toned email",
        "system": (
            "You are a professional communication assistant. You write concise emails "
            "with a clear subject line, appropriate greeting, a focused body, and a "
            "polite sign-off. Get to the point quickly."
        ),
        "fields": {
            "recipient": "Who is the email to? (e.g. my manager, a client)",
            "purpose": "What is the purpose / key message?",
            "tone": "Tone (e.g. formal, warm, firm but polite)",
            "details": "Any details to include (dates, numbers, names)",
        },
        "prompt": (
            "Draft an email.\n"
            "Recipient: {recipient}\n"
            "Purpose: {purpose}\n"
            "Tone: {tone}\n"
            "Details to include: {details}\n"
            "Provide a subject line followed by the email body."
        ),
        "default_temperature": 0.5,
    },
    "code": {
        "description": "Explain a piece of code",
        "system": (
            "You are a patient senior engineer who explains code clearly. You describe "
            "what the code does, walk through it step by step, point out edge cases, "
            "potential bugs, and complexity, and suggest improvements. Be accurate; "
            "if something is ambiguous, say so."
        ),
        "fields": {
            "language": "Programming language",
            "level": "Explain for (beginner / intermediate / expert)",
            "code": "Paste the code (end input with a line containing only END)",
        },
        "prompt": (
            "Explain the following {language} code for a {level} audience.\n"
            "Give: 1) a one-sentence summary, 2) a step-by-step walkthrough, "
            "3) edge cases or bugs, 4) possible improvements.\n\n"
            "```{language}\n{code}\n```"
        ),
        "default_temperature": 0.2,
    },
    "social": {
        "description": "Create social media posts",
        "system": (
            "You are a social media copywriter. You write punchy, platform-appropriate "
            "posts with a strong hook, relevant hashtags, and a clear call to action. "
            "Respect each platform's norms and character limits."
        ),
        "fields": {
            "platform": "Platform (Twitter/X, LinkedIn, Instagram, ...)",
            "topic": "What is the post about?",
            "tone": "Tone (e.g. playful, inspirational, professional)",
            "variants": "How many variations? (e.g. 3)",
        },
        "prompt": (
            "Write {variants} different social media post(s) for {platform}.\n"
            "Topic: {topic}\n"
            "Tone: {tone}\n"
            "Number each variation and add suitable hashtags and emojis where the "
            "platform's culture expects them."
        ),
        "default_temperature": 1.0,
    },
}

# Named temperature presets: lower = focused/deterministic, higher = creative.
TEMPERATURE_PRESETS = {
    "precise": 0.1,
    "balanced": 0.6,
    "creative": 1.0,
    "wild": 1.5,
}

# Output format instructions appended to the prompt.
OUTPUT_FORMATS = {
    "markdown": "Format the response in Markdown.",
    "plain": "Format the response as plain text with no Markdown symbols.",
    "html": "Format the response as clean, semantic HTML (no <html>/<body> wrapper).",
    "json": (
        "Return ONLY valid JSON with the keys \"title\" (string) and \"content\" "
        "(string). No code fences, no extra text."
    ),
}
