"""Interactive command-line interface for the AI writing assistant.

Examples:
    python app.py                       # fully interactive menu
    python app.py --template email --temperature precise --format plain
    python app.py --template blog --temperature 0.8 --save post.md
"""

import argparse
import sys

from assistant import WritingAssistant
from templates import OUTPUT_FORMATS, TEMPERATURE_PRESETS, TEMPLATES


def ask(prompt_text: str, default: str | None = None) -> str:
    suffix = f" [{default}]" if default else ""
    value = input(f"{prompt_text}{suffix}: ").strip()
    return value or (default or "")


def read_multiline(prompt_text: str) -> str:
    print(f"{prompt_text}")
    lines = []
    while True:
        line = input()
        if line.strip() == "END":
            break
        lines.append(line)
    return "\n".join(lines)


def choose_template() -> str:
    print("\nWhat would you like to write?")
    names = list(TEMPLATES)
    for i, name in enumerate(names, 1):
        print(f"  {i}. {name:<7} - {TEMPLATES[name]['description']}")
    while True:
        choice = input("Pick a number or name: ").strip().lower()
        if choice.isdigit() and 1 <= int(choice) <= len(names):
            return names[int(choice) - 1]
        if choice in TEMPLATES:
            return choice
        print("Invalid choice, try again.")


def collect_fields(template_name: str) -> dict:
    fields = {}
    for field, help_text in TEMPLATES[template_name]["fields"].items():
        if field == "code":
            fields[field] = read_multiline(f"{help_text}:")
        else:
            fields[field] = ask(help_text)
    return fields


def main() -> int:
    parser = argparse.ArgumentParser(description="AI Writing Assistant (Gemini)")
    parser.add_argument("--template", choices=TEMPLATES, help="Writing mode")
    parser.add_argument(
        "--temperature",
        help=f"0.0-2.0 or preset: {', '.join(TEMPERATURE_PRESETS)} (default: per template)",
    )
    parser.add_argument("--format", choices=OUTPUT_FORMATS, default="markdown")
    parser.add_argument("--model", help="Gemini model name (default from GEMINI_MODEL or gemini-2.5-flash)")
    parser.add_argument("--max-tokens", type=int, default=2048)
    parser.add_argument("--save", metavar="FILE", help="Save the output to a file")
    args = parser.parse_args()

    try:
        kwargs = {"model": args.model} if args.model else {}
        bot = WritingAssistant(**kwargs)
    except RuntimeError as e:
        print(f"Error: {e}")
        return 1

    template_name = args.template or choose_template()
    fields = collect_fields(template_name)

    print("\nGenerating...\n")
    try:
        result = bot.generate(
            template_name,
            fields,
            temperature=args.temperature,
            output_format=args.format,
            max_tokens=args.max_tokens,
        )
    except Exception as e:  # API errors, bad input, etc.
        print(f"Error: {e}")
        return 1

    print(result)

    if args.save:
        with open(args.save, "w", encoding="utf-8") as f:
            f.write(result)
        print(f"\nSaved to {args.save}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
