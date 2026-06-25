"""
AI-Powered Document Summarization System — CLI
Task ID: AI-INT-1 | Teyzix Core Internship (June Batch)
Author: Hassan (FA23-BAI-019)

Usage:
    python main.py                         # interactive mode
    python main.py --file doc.txt          # summarize a file
    python main.py --file doc.pdf          # summarize a PDF
    python main.py --file doc.txt --ratio 0.4 --method tfidf
    python main.py --file doc.txt --export output.txt
"""

import argparse
import sys
import os

from summarizer import summarize, analyze_document
from file_handler import load_document, export_summary


# ─── Display Helpers ──────────────────────────────────────────────────────────

def print_separator(char="─", width=60):
    print(char * width)


def display_results(text: str, result: dict, analytics: dict, show_original: bool = True):
    """Pretty-print summarization results and analytics."""

    print_separator("═")
    print("  📄  AI DOCUMENT SUMMARIZATION SYSTEM")
    print("  Teyzix Core Internship | Task AI-INT-1")
    print_separator("═")

    # Document stats
    print("\n📊 DOCUMENT ANALYTICS")
    print_separator()
    print(f"  Total Words      : {analytics['total_words']}")
    print(f"  Unique Words     : {analytics['unique_words']}")
    print(f"  Total Sentences  : {analytics['total_sentences']}")
    print(f"  Summary Sentences: {len(result['selected_indices'])}")
    compression = round(
        (1 - len(result["selected_indices"]) / max(analytics["total_sentences"], 1)) * 100, 1
    )
    print(f"  Compression Rate : {compression}%")

    # Top keywords
    print("\n🔑 TOP KEYWORDS")
    print_separator()
    kw_line = "  " + "  |  ".join(f"{w} ({c})" for w, c in analytics["top_keywords"][:8])
    print(kw_line)

    # Sentence importance
    print("\n⭐ MOST IMPORTANT SENTENCES (scored)")
    print_separator()
    for i, (sent, score) in enumerate(list(analytics["sentence_importance"].items())[:3], 1):
        display = sent if len(sent) <= 120 else sent[:117] + "..."
        print(f"  {i}. [{score}] {display}")

    # Original vs Summary
    if show_original:
        print("\n📝 ORIGINAL TEXT")
        print_separator()
        orig = text.strip()
        print(f"  {orig[:600]}{'...' if len(orig) > 600 else ''}")

    print("\n✅ GENERATED SUMMARY")
    print_separator()
    print(f"\n{result['summary']}\n")
    print_separator("═")


# ─── Interactive Mode ─────────────────────────────────────────────────────────

def interactive_mode():
    print_separator("═")
    print("  🤖  AI Document Summarization System")
    print("  Teyzix Core Internship — Task AI-INT-1")
    print_separator("═")
    print("\nOptions:")
    print("  1. Type / Paste text directly")
    print("  2. Load from file (.txt or .pdf)")
    print_separator()

    choice = input("\nChoose input method [1/2]: ").strip()

    if choice == "2":
        path = input("Enter file path: ").strip().strip('"')
        try:
            text = load_document(path)
            print(f"[✓] Loaded {len(text)} characters from file.")
        except Exception as e:
            print(f"[✗] Error: {e}")
            sys.exit(1)
    else:
        print("\nPaste your text below. Type END on a new line when done:\n")
        lines = []
        while True:
            line = input()
            if line.strip().upper() == "END":
                break
            lines.append(line)
        text = "\n".join(lines)

    if not text.strip():
        print("[✗] No text provided.")
        sys.exit(1)

    # Options
    print("\n--- Summarization Options ---")
    ratio_input = input("Summary length ratio (0.1 - 0.9, default 0.3): ").strip()
    ratio = float(ratio_input) if ratio_input else 0.3

    method_input = input("Method — tfidf / frequency (default tfidf): ").strip().lower()
    method = method_input if method_input in ("tfidf", "frequency") else "tfidf"

    export_path = input("Export summary to file? (leave blank to skip): ").strip()

    # Run
    try:
        result = summarize(text, ratio=ratio, method=method)
        analytics = analyze_document(text)
        display_results(text, result, analytics)

        if export_path:
            export_summary(result["summary"], export_path)

    except Exception as e:
        print(f"[✗] Summarization error: {e}")
        sys.exit(1)


# ─── CLI Mode ─────────────────────────────────────────────────────────────────

def cli_mode(args):
    # Load text
    if args.file:
        try:
            text = load_document(args.file)
            print(f"[✓] Loaded: {args.file}  ({len(text)} characters)")
        except Exception as e:
            print(f"[✗] {e}")
            sys.exit(1)
    elif args.text:
        text = args.text
    else:
        print("[✗] Provide --file or --text argument.")
        sys.exit(1)

    method = args.method if args.method in ("tfidf", "frequency") else "tfidf"
    ratio = max(0.1, min(0.9, args.ratio))

    try:
        result = summarize(text, ratio=ratio, method=method)
        analytics = analyze_document(text)
        display_results(text, result, analytics, show_original=not args.no_original)

        if args.export:
            export_summary(result["summary"], args.export)

    except Exception as e:
        print(f"[✗] Error: {e}")
        sys.exit(1)


# ─── Entry Point ──────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(
        description="AI-Powered Document Summarization System — Teyzix Core AI-INT-1"
    )
    parser.add_argument("--file", type=str, help="Path to .txt or .pdf file")
    parser.add_argument("--text", type=str, help="Direct text input")
    parser.add_argument("--ratio", type=float, default=0.3, help="Summary ratio (default 0.3)")
    parser.add_argument(
        "--method",
        type=str,
        default="tfidf",
        choices=["tfidf", "frequency"],
        help="Scoring method (default: tfidf)",
    )
    parser.add_argument("--export", type=str, help="Export summary to this file path")
    parser.add_argument(
        "--no-original", action="store_true", help="Hide original text in output"
    )

    args = parser.parse_args()

    # If no arguments passed → interactive mode
    if len(sys.argv) == 1:
        interactive_mode()
    else:
        cli_mode(args)


if __name__ == "__main__":
    main()
