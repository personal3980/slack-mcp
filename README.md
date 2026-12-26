# Slack MCP · Local code helper

Post a request in Slack and get the generated files on your computer. The app checks one channel for new messages from one authorized member, sends the request to OpenAI, saves the files under [`project/`](project/), and replies in the Slack thread with the saved paths.

The app runs in a Python virtual environment. It connects to Slack through the Web API, so you can use it without Docker, Socket Mode, event subscriptions, or a public server.

## Before you start

- Install [Git](https://git-scm.com/downloads) and [Python 3.13](https://www.python.org/downloads/).
- Choose a Slack workspace where you can install an app. Use a dedicated channel such as `#important` because the worker sends each eligible message to OpenAI.
- Create an [OpenAI API key](https://platform.openai.com/api-keys) with access to [GPT-6 Luna](https://developers.openai.com/api/docs/models/gpt-6-luna). API usage is billed to your OpenAI project.

## 1. Clone the repository and install dependencies

Run these commands in a terminal. If you already have the repository, open its root folder and skip the clone.

```sh
git clone https://github.com/personal3980/slack-mcp.git
cd slack-mcp
```

Choose the commands for your operating system. They run Python directly from the virtual environment, so activation is optional. Copy the environment template only on first setup to preserve any existing credentials.

**macOS or Linux**

```sh
python3.13 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
cp -n .env.example .env
```

**Windows PowerShell**

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
```

## 2. Connect your Slack workspace

1. Open [Slack Apps](https://api.slack.com/apps). Choose **Create New App → From scratch**, give it a name such as `testapp`, and select your workspace. If you already have a bot, open its settings instead.
2. Under **OAuth & Permissions → Scopes → Bot Token Scopes**, add the three scopes for your channel type from the table below.
3. Choose **Install to Workspace** and approve the permissions. If you changed an installed app's scopes, reinstall it.
4. Under **OAuth & Permissions**, copy the **Bot User OAuth Token** beginning with `xoxb-`. Save it as `SLACK_BOT_TOKEN` in your local `.env`.
5. In the target Slack channel, type `/invite @testapp`, replacing `testapp` with your bot's name. Select the app and send the command.

| What the bot does | Public channel | Private channel |
| --- | --- | --- |
| [Check channel membership](https://docs.slack.dev/reference/methods/conversations.info/) | `channels:read` | `groups:read` |
| [Read channel messages](https://docs.slack.dev/reference/methods/conversations.history/) | `channels:history` | `groups:history` |
| [Reply in a thread](https://docs.slack.dev/reference/methods/chat.postMessage/) | `chat:write` | `chat:write` |

## 3. Set your local credentials and IDs

Open `.env` in the repository root. **Replace the channel ID already in the template** with the ID from your own workspace.

- **Channel ID** — In Slack, click the channel name, open **About**, and copy the channel ID at the bottom. Use the ID, even if your channel is also called `#important`.
- **Member ID** — Open your own Slack profile, select **… → Copy member ID**, and paste it into `SLACK_USER_ID`. This is the person who will post requests. The app accepts one member ID.

Your file should follow this format. Replace all four placeholders with your own values.

```dotenv
SLACK_BOT_TOKEN=your_bot_user_oauth_token
SLACK_CHANNEL_ID=your_channel_id
SLACK_USER_ID=your_member_id
OPENAI_CHAT_API_KEY=your_openai_api_key
OPENAI_MODEL=gpt-6-luna
```

Keep secrets in `.env`, which Git ignores. Never put real tokens in [`.env.example`](.env.example), Slack messages, or generated project files. Restart the app after changing `.env`. Variables already set in the shell take precedence.

## 4. Start the app and verify the connection

From the repository root, run the **Start the worker** command for your platform. The tests are optional.

| Platform | Start the worker | Run the offline tests |
| --- | --- | --- |
| macOS or Linux | `.venv/bin/python main.py` | `.venv/bin/python -m unittest -v` |
| Windows PowerShell | `.\.venv\Scripts\python.exe main.py` | `.\.venv\Scripts\python.exe -m unittest -v` |

Keep one instance running and your computer awake. Press **Ctrl+C** in the terminal to stop it. The worker checks Slack about every five seconds and processes requests in order. It skips messages posted before startup, bot messages, and messages from other users.

Open [http://127.0.0.1:8000/health](http://127.0.0.1:8000/health). For a channel called `#important`, a healthy startup looks like this.

```json
{
  "channel": "#important",
  "last_result": null,
  "error": null,
  "watching": true
}
```

The health check shows the Slack worker's status. The first generation request also checks that your OpenAI key can use the configured model. The offline tests use simulated responses and temporary folders, so you can run them without live credentials.

## 5. Create and edit your first project

From the authorized Slack account, post a **new top-level message** in the configured channel. No bot mention is needed.

> Create a Python project named temperature_converter. Write main.py to convert Celsius to Fahrenheit and add a README.md with one example.

Check the bot's thread reply for the actual paths. A typical result on your computer looks like this.

```text
slack-mcp/
└── project/
    └── temperature_converter/
        ├── main.py
        └── README.md
```

Each new project gets a separate folder. If `temperature_converter` already exists, the next one becomes `temperature_converter_2`. A single message can also request multiple independent projects.

For an edit, use the folder name from the reply in another **top-level message**. The worker does not monitor thread replies.

> edit temperature_converter: Add Fahrenheit-to-Celsius conversion and update the README.

The same syntax works with `update`, `modify`, or `fix`. To edit an older file directly under `project/`, use a request such as `update prime_numbers.py to accept a maximum value`.

### What the app reads and writes

- For an edit, the app sends the instruction and eligible files directly inside the selected folder to OpenAI. Keep confidential material out of that folder.
- Supported files are `.py`, `.md`, `.txt`, `.json`, `.html`, `.css`, `.js`, and `.ts`. The app skips links and existing files over 50,000 bytes. Generated filenames cannot contain directory paths.
- The app saves changes automatically and checks Python syntax. The worker never executes generated code. Review it before running it, and check `git status --short` before committing because generated files may appear in Git.

## Optional · Reuse the Slack tools

[slack_tools.py](slack_tools.py) creates one Slack Web API client. Other Python modules in the same app can import its async functions.

```python
from slack_tools import read_messages

async def recent_messages():
    return await read_messages()
```

For an MCP client, start the app and use **Streamable HTTP** with `http://127.0.0.1:8000/mcp`. The server exposes three tools.

| Tool | Purpose |
| --- | --- |
| `channel_info()` | Return the channel ID, name, and bot membership status. |
| `read_messages(after="")` | Read recent human messages, optionally after a Slack timestamp. |
| `reply(thread_ts, text)` | Post a reply using the original message's `ts`. |

Keep the MCP endpoint on localhost. It has no separate authentication. Local clients can read channel messages and post replies. The `SLACK_USER_ID` restriction applies to the code-generation worker.

## Troubleshooting

| Symptom | What to check |
| --- | --- |
| `ModuleNotFoundError` | Run the install command for your platform and start the app with the same virtual environment's Python. |
| `KeyError` for a setting | Check that the file is named `.env`, sits beside `main.py`, and contains all five settings. |
| `invalid_auth`, `missing_scope`, or `not_in_channel` | Check the bot token and workspace, reinstall after scope changes, and invite the bot to the channel. |
| The bot stays silent | Check `/health`, compare both Slack IDs with `.env`, and send a new top-level message after startup. |
| `AuthenticationError`, `NotFoundError`, or `RateLimitError` during generation | Check `OPENAI_CHAT_API_KEY`, model access, API billing, and usage limits. |
| `ValueError` during an edit | Check the exact folder name in the last reply and confirm the files did not change while Luna was working. |
| Port 8000 is already in use | Check the health URL first. Stop any previous copy before starting another. |
