"""
Google Sheets AI Agent
======================
Uses Claude (tool use) to read and write a Google Sheet based on
natural-language instructions.

Usage:
    python agent.py "Summarise the data in Sheet1"
    python agent.py "Add a new row with Name=Alice, Score=95, Grade=A"
    python agent.py  # prompts interactively if no argument given

Required environment variables (see .env.example):
    ANTHROPIC_API_KEY      — your Anthropic API key
    SPREADSHEET_ID         — the Google Sheet ID from its URL
    GOOGLE_CREDENTIALS_PATH — path to your service-account JSON (default: credentials.json)
"""

import json
import os
import sys

import anthropic
from dotenv import load_dotenv

from sheets_tools import (
    append_rows,
    clear_range,
    get_sheets_service,
    get_spreadsheet_info,
    read_range,
    write_range,
)

load_dotenv()

# ---------------------------------------------------------------------------
# Tool definitions — these are sent to Claude so it knows what it can call
# ---------------------------------------------------------------------------
TOOLS = [
    {
        "name": "get_spreadsheet_info",
        "description": (
            "Get the spreadsheet title and a list of all sheets with their names "
            "and dimensions (row/column count). Call this first when you need to "
            "understand the structure of the spreadsheet."
        ),
        "input_schema": {"type": "object", "properties": {}, "required": []},
    },
    {
        "name": "read_range",
        "description": (
            "Read cell values from a range in the Google Sheet. "
            "Returns a 2-D array where each inner array is a row. "
            "Use A1 notation, e.g. 'Sheet1!A1:D10' or just 'A1:B5' for the first sheet."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "range": {
                    "type": "string",
                    "description": "A1 notation range, e.g. 'Sheet1!A1:D20'",
                }
            },
            "required": ["range"],
        },
    },
    {
        "name": "write_range",
        "description": (
            "Write values to a range in the Google Sheet, overwriting existing content. "
            "Values is a 2-D array: each inner array is one row. "
            "Formulas (e.g. '=SUM(A1:A10)') are supported."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "range": {
                    "type": "string",
                    "description": "A1 notation range to write to, e.g. 'Sheet1!B2:D4'",
                },
                "values": {
                    "type": "array",
                    "description": "2-D array of values. Each inner array is a row.",
                    "items": {"type": "array"},
                },
            },
            "required": ["range", "values"],
        },
    },
    {
        "name": "append_rows",
        "description": (
            "Append one or more rows after the last row that contains data. "
            "Use this to add new records without overwriting existing ones."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "range": {
                    "type": "string",
                    "description": "Sheet name or range indicating which sheet to append to, e.g. 'Sheet1'",
                },
                "values": {
                    "type": "array",
                    "description": "2-D array of rows to append.",
                    "items": {"type": "array"},
                },
            },
            "required": ["range", "values"],
        },
    },
    {
        "name": "clear_range",
        "description": "Clear all values from a range (cell formatting is preserved).",
        "input_schema": {
            "type": "object",
            "properties": {
                "range": {
                    "type": "string",
                    "description": "A1 notation range to clear, e.g. 'Sheet1!A2:Z1000'",
                }
            },
            "required": ["range"],
        },
    },
]

SYSTEM_PROMPT = """You are a precise and helpful AI agent that operates on Google Sheets.

When given a task:
1. Start by calling get_spreadsheet_info to understand the sheet structure (unless the task makes the target range obvious).
2. Read relevant data before making any modifications.
3. Use the most appropriate tool for the job.
4. After completing the task, give a brief, clear summary of exactly what was done.

Rules:
- Never guess a range — verify it first with get_spreadsheet_info or read_range.
- When writing data, preserve existing headers unless explicitly told to change them.
- If a task is ambiguous, make a reasonable assumption and state it in your reply.
- Confirm every write/append/clear action in your final response.
"""


# ---------------------------------------------------------------------------
# Tool dispatcher
# ---------------------------------------------------------------------------
def dispatch_tool(name: str, tool_input: dict, service, spreadsheet_id: str) -> str:
    """Call the appropriate sheets_tools function and return JSON string result."""
    if name == "get_spreadsheet_info":
        result = get_spreadsheet_info(service, spreadsheet_id)
    elif name == "read_range":
        result = read_range(service, spreadsheet_id, tool_input["range"])
    elif name == "write_range":
        result = write_range(
            service, spreadsheet_id, tool_input["range"], tool_input["values"]
        )
    elif name == "append_rows":
        result = append_rows(
            service, spreadsheet_id, tool_input["range"], tool_input["values"]
        )
    elif name == "clear_range":
        result = clear_range(service, spreadsheet_id, tool_input["range"])
    else:
        result = {"error": f"Unknown tool: {name}"}

    return json.dumps(result)


# ---------------------------------------------------------------------------
# Agent loop
# ---------------------------------------------------------------------------
def run_agent(task: str, spreadsheet_id: str, credentials_path: str) -> str:
    """
    Run the agent for a single task.
    Returns the final text response from Claude.
    """
    client = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])
    service = get_sheets_service(credentials_path)

    messages = [{"role": "user", "content": task}]

    print(f"\nTask: {task}")
    print("=" * 60)

    final_response = ""

    while True:
        response = client.messages.create(
            model="claude-opus-4-6",
            max_tokens=4096,
            system=SYSTEM_PROMPT,
            tools=TOOLS,
            messages=messages,
        )

        # Print any text the agent outputs in this turn
        for block in response.content:
            if hasattr(block, "text") and block.text:
                print(f"\nAgent: {block.text}")
                final_response = block.text

        # Stop if Claude is done
        if response.stop_reason == "end_turn":
            break

        # Stop if no tool calls (safety guard)
        if response.stop_reason != "tool_use":
            break

        # Execute each tool call
        tool_results = []
        for block in response.content:
            if block.type != "tool_use":
                continue

            print(f"\n[Tool] {block.name}")
            print(f"  Input : {json.dumps(block.input)}")

            try:
                result_json = dispatch_tool(
                    block.name, block.input, service, spreadsheet_id
                )
                print(f"  Result: {result_json[:300]}{'...' if len(result_json) > 300 else ''}")
                tool_results.append(
                    {
                        "type": "tool_result",
                        "tool_use_id": block.id,
                        "content": result_json,
                    }
                )
            except Exception as exc:
                error_json = json.dumps({"error": str(exc)})
                print(f"  Error : {error_json}")
                tool_results.append(
                    {
                        "type": "tool_result",
                        "tool_use_id": block.id,
                        "content": error_json,
                        "is_error": True,
                    }
                )

        # Feed results back into the conversation
        messages.append({"role": "assistant", "content": response.content})
        messages.append({"role": "user", "content": tool_results})

    return final_response


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------
def main():
    spreadsheet_id = os.environ.get("SPREADSHEET_ID", "").strip()
    credentials_path = os.environ.get("GOOGLE_CREDENTIALS_PATH", "credentials.json")

    if not spreadsheet_id:
        print("Error: SPREADSHEET_ID environment variable is not set.")
        print("  Set it in your .env file or export it before running.")
        sys.exit(1)

    if not os.path.exists(credentials_path):
        print(f"Error: credentials file not found at '{credentials_path}'.")
        print("  Set GOOGLE_CREDENTIALS_PATH in your .env file to the correct path.")
        sys.exit(1)

    if not os.environ.get("ANTHROPIC_API_KEY"):
        print("Error: ANTHROPIC_API_KEY environment variable is not set.")
        sys.exit(1)

    # Accept task as CLI argument or prompt interactively
    if len(sys.argv) > 1:
        task = " ".join(sys.argv[1:])
    else:
        task = input("What would you like the agent to do with your sheet?\n> ").strip()
        if not task:
            print("No task provided. Exiting.")
            sys.exit(0)

    run_agent(task, spreadsheet_id, credentials_path)


if __name__ == "__main__":
    main()
