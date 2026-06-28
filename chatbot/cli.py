"""
GroqChat CLI — blazing-fast AI chat powered by Groq.
Run with: python -m chatbot.cli

Commands:
  /help         Show all commands
  /models       List available models
  /model <name> Switch model mid-conversation
  /cost         Show token usage and spend
  /clear        Wipe history and start fresh
  /summary      Summarize chat in 3 bullet points
  /save [file]  Save conversation to JSON
  /load [file]  Load conversation from JSON
  /quit         Exit
"""
import argparse
from dotenv import load_dotenv
load_dotenv()  # must run before providers.py lazily creates the client

from colorama import init as colorama_init, Fore, Style
colorama_init(autoreset=True)

from chatbot.memory import ConversationManager
from chatbot.providers import call_model
from chatbot.pricing import compute_cost, PRICING, DEFAULT_MODEL, AVAILABLE_MODELS

TOKEN_WARN_THRESHOLD = 0.80

HELP_TEXT = f"""\
{Fore.CYAN}┌─────────────────────────────────────────┐
│              GroqChat Commands          │
├─────────────────────────────────────────┤
│  /help              Show this help      │
│  /models            List all models     │
│  /model <name>      Switch model        │
│  /cost              Token usage & cost  │
│  /clear             Wipe history        │
│  /summary           Summarize chat      │
│  /save [file]       Save to JSON        │
│  /load [file]       Load from JSON      │
│  /quit              Exit                │
└─────────────────────────────────────────┘{Style.RESET_ALL}
"""


def _token_warning(memory: ConversationManager, print_fn) -> None:
    used = memory.total_tokens()
    ratio = used / memory.max_tokens if memory.max_tokens else 0
    if ratio >= TOKEN_WARN_THRESHOLD:
        pct = int(ratio * 100)
        print_fn(
            f"{Fore.YELLOW}⚠  {used}/{memory.max_tokens} tokens used ({pct}%) — "
            f"old messages will be trimmed soon.{Style.RESET_ALL}"
        )


def run(model: str, system_prompt: str, max_tokens: int,
        input_fn=input, print_fn=print):
    memory = ConversationManager(system_prompt=system_prompt, max_tokens=max_tokens)
    total_cost = 0.0
    total_tokens_used = 0
    current_model = model

    rates = PRICING.get(current_model, {})
    print_fn(
        f"\n{Fore.CYAN}╔══════════════════════════════════════════════╗\n"
        f"║         GroqChat CLI  ⚡  Powered by Groq    ║\n"
        f"╚══════════════════════════════════════════════╝{Style.RESET_ALL}\n"
        f"  {Fore.WHITE}Model  :{Fore.GREEN}  {current_model}{Style.RESET_ALL}\n"
        f"  {Fore.WHITE}Pricing:{Fore.GREEN}  ${rates.get('input', 0):.2f}/M in  "
        f"· ${rates.get('output', 0):.2f}/M out{Style.RESET_ALL}\n"
        f"  {Fore.WHITE}Context:{Fore.GREEN}  {max_tokens} token budget (sliding window){Style.RESET_ALL}\n"
        f"  Type {Fore.CYAN}/help{Style.RESET_ALL} for commands.\n"
    )

    while True:
        try:
            raw = input_fn(f"{Fore.WHITE}you> {Style.RESET_ALL}").strip()
        except (EOFError, KeyboardInterrupt):
            print_fn(f"\n{Fore.CYAN}Goodbye! 👋{Style.RESET_ALL}")
            return

        if not raw:
            continue

        # ── commands ────────────────────────────────────────────────────────
        if raw in ("/quit", "/exit", "quit", "exit"):
            print_fn(f"{Fore.CYAN}Goodbye! 👋{Style.RESET_ALL}")
            return

        if raw == "/help":
            print_fn(HELP_TEXT)
            continue

        if raw == "/models":
            print_fn(f"\n{Fore.CYAN}Available Groq models:{Style.RESET_ALL}")
            for m, r in PRICING.items():
                marker = f"{Fore.GREEN} ← active{Style.RESET_ALL}" if m == current_model else ""
                print_fn(f"  {Fore.WHITE}{m}{Style.RESET_ALL}  "
                         f"(${r['input']:.2f}/M in · ${r['output']:.2f}/M out){marker}")
            print_fn("")
            continue

        if raw.startswith("/model "):
            new_model = raw[7:].strip()
            if new_model not in PRICING:
                print_fn(f"{Fore.RED}Unknown model: {new_model}\n"
                         f"Type /models to see available options.{Style.RESET_ALL}")
            else:
                current_model = new_model
                r = PRICING[current_model]
                print_fn(f"{Fore.CYAN}✓ Switched to {current_model}  "
                         f"(${r['input']:.2f}/M in · ${r['output']:.2f}/M out){Style.RESET_ALL}")
            continue

        if raw == "/cost":
            print_fn(
                f"{Fore.CYAN}Tokens used : {total_tokens_used}\n"
                f"Total cost  : ${total_cost:.6f}{Style.RESET_ALL}"
            )
            continue

        if raw == "/clear":
            memory.clear(system_prompt)
            total_cost = 0.0
            total_tokens_used = 0
            print_fn(f"{Fore.CYAN}✓ Conversation cleared.{Style.RESET_ALL}")
            continue

        if raw == "/summary":
            non_system = [m for m in memory.messages if m["role"] != "system"]
            if not non_system:
                print_fn(f"{Fore.YELLOW}Nothing to summarize yet.{Style.RESET_ALL}")
                continue
            summary_mem = ConversationManager(
                system_prompt="You are a concise summarizer.",
                max_tokens=max_tokens,
            )
            convo_text = "\n".join(
                f"{m['role'].upper()}: {m['content']}" for m in non_system
            )
            summary_mem.add("user",
                f"Summarize this conversation in exactly 3 bullet points:\n\n{convo_text}")
            try:
                reply, usage = call_model(current_model, summary_mem.messages)
            except Exception as e:
                print_fn(f"{Fore.RED}Error: {e}{Style.RESET_ALL}")
                continue
            cost = compute_cost(current_model, usage)
            total_cost += cost
            total_tokens_used += usage["input_tokens"] + usage["output_tokens"]
            print_fn(f"\n{Fore.GREEN}📋 Summary:\n{reply}{Style.RESET_ALL}\n")
            continue

        if raw.startswith("/save"):
            parts = raw.split(maxsplit=1)
            path = parts[1] if len(parts) == 2 else "conversation.json"
            try:
                memory.save(path)
                print_fn(f"{Fore.CYAN}✓ Saved to {path}{Style.RESET_ALL}")
            except Exception as e:
                print_fn(f"{Fore.RED}Save failed: {e}{Style.RESET_ALL}")
            continue

        if raw.startswith("/load"):
            parts = raw.split(maxsplit=1)
            path = parts[1] if len(parts) == 2 else "conversation.json"
            try:
                memory.load(path)
                print_fn(f"{Fore.CYAN}✓ Loaded from {path}{Style.RESET_ALL}")
            except FileNotFoundError:
                print_fn(f"{Fore.RED}File not found: {path}{Style.RESET_ALL}")
            except Exception as e:
                print_fn(f"{Fore.RED}Load failed: {e}{Style.RESET_ALL}")
            continue

        if raw.startswith("/"):
            print_fn(f"{Fore.YELLOW}Unknown command: {raw}  (type /help){Style.RESET_ALL}")
            continue

        # ── normal chat message ─────────────────────────────────────────────
        memory.add("user", raw)
        _token_warning(memory, print_fn)

        print_fn(f"{Fore.YELLOW}⚡ thinking...{Style.RESET_ALL}", end="\r")

        try:
            reply, usage = call_model(current_model, memory.messages)
        except EnvironmentError as e:
            print_fn(f"{Fore.RED}{e}{Style.RESET_ALL}")
            return
        except Exception as e:
            print_fn(f"{Fore.RED}API error: {e}{Style.RESET_ALL}")
            memory.messages.pop()  # roll back failed user message
            continue

        memory.add("assistant", reply)

        cost = compute_cost(current_model, usage)
        total_cost += cost
        total_tokens_used += usage["input_tokens"] + usage["output_tokens"]

        print_fn(f"\n{Fore.GREEN}groq> {reply}{Style.RESET_ALL}")
        print_fn(
            f"   {Fore.WHITE}[{usage['input_tokens']} in / {usage['output_tokens']} out tokens"
            f" | ${cost:.6f} this turn | ${total_cost:.6f} total]{Style.RESET_ALL}\n"
        )


def main():
    parser = argparse.ArgumentParser(
        description="GroqChat CLI — blazing-fast AI chat via Groq",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="Models: " + ", ".join(AVAILABLE_MODELS),
    )
    parser.add_argument(
        "--model", default=DEFAULT_MODEL, choices=AVAILABLE_MODELS,
        help=f"Model to use (default: {DEFAULT_MODEL})",
    )
    parser.add_argument(
        "--system", default="You are a helpful, concise assistant.",
        help="System prompt",
    )
    parser.add_argument(
        "--persona", default=None,
        help='Custom persona, e.g. --persona "You are a Python tutor"',
    )
    parser.add_argument(
        "--max-tokens", type=int, default=4000,
        help="Sliding-window token budget (default: 4000)",
    )
    args = parser.parse_args()
    system_prompt = args.persona if args.persona else args.system
    run(args.model, system_prompt, args.max_tokens)


if __name__ == "__main__":
    main()
