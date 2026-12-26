# Local Slack code helper

Run the app from this folder using the local Python virtual environment.

```sh
.venv/bin/python main.py
```

Keep one copy running. Press Ctrl+C to stop a foreground run. No Docker, public URL or Socket Mode token is needed.

Post a **new top-level message** in `#important` from the account in `SLACK_USER_ID`.

> Create a Python program called odd_even.py that checks if a number is odd or even.

Each new project gets its own folder under [project/](project/). The Slack thread shows the saved paths. For example, two requests can create `project/odd_even/main.py` and `project/calculator/main.py`. Related files stay together, and repeated names get a suffix such as `odd_even_2`.

To change an existing project, post a new top-level message using its folder name.

> edit odd_even: Add a README with example inputs and outputs.

Older files directly inside `project/` stay where they are. You can still ask for changes with a message like `update prime_numbers.py to accept a maximum value`.

The app checks every five seconds and processes messages in order. It skips old messages on startup, bot messages and other users. [Check local status](http://127.0.0.1:8000/health).

## Reuse Slack in another Python page

[slack_tools.py](slack_tools.py) creates the Slack Web API client once. Import its async functions from any route in the same app.

```python
from slack_tools import channel_info, read_messages, reply

async def recent_messages():
    return await read_messages()
```

Other local MCP clients can connect to `http://127.0.0.1:8000/mcp` using Streamable HTTP. The same three tools are available there. Keep this endpoint on localhost. It allows local clients to read the channel and post replies.

## Configuration

- [main.py](main.py) sends the instruction to Luna. For edits it includes supported files from the selected folder. Keep secrets out of `project/`. The app checks Python syntax without running generated code.
- Supported extensions are `.py`, `.md`, `.txt`, `.json`, `.html`, `.css`, `.js` and `.ts`. Existing files over 50,000 bytes and links are skipped.
- Store credentials in the ignored `.env`. Restart after changing them. For a fresh checkout, copy [.env.example](.env.example) to `.env`, fill in the settings and use Python 3.13.

```sh
python3.13 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python main.py
```
