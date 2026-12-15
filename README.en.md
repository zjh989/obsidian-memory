# Obsidian Memory

Save Codex project notes to your local Obsidian vault. In a new chat, ask what changed, which tests passed and what remains.

[中文](README.md) · [Download the full bundle v1.0.0](https://github.com/zjh989/obsidian-memory/releases/download/v1.0.0/Obsidian-Memory-v1.0.0.zip)

| Goal | Download |
| --- | --- |
| Save project updates, search notes across chats or import ChatGPT exports | [Windows skill](https://github.com/zjh989/obsidian-memory/releases/download/v1.0.0/Obsidian-Memory-Skill-v1.0.0.zip) |
| Automatically save visible ChatGPT conversations as Markdown | [Edge / Chrome extension](https://github.com/zjh989/obsidian-memory/releases/download/v1.0.0/Obsidian-Chat-Capture-v2.3.1.zip) |

You can use either component on its own. For web capture only, [skip to the extension](#install-the-browser-extension).

## Try it in Codex

At the end of a session:

> $obsidian-memory Save today's changes, test results and open tasks for the unit converter.

In a new chat:

> $obsidian-memory Where did we leave the unit converter? Show the note path. Read only.

## Install the skill

Use Windows, Python 3.11+ and a Codex client with local skill support. Open your vault in Obsidian once. The skill instructions and note headings are mainly in Chinese.

1. Unzip the download and open PowerShell in the folder containing `SKILL.md`.
2. On first use, copy `example.json` to `local.json`. Replace the paths below with your own. Keep the state folder outside the vault.

~~~json
{
  "vault": "D:/Notes",
  "state": "D:/MemoryState",
  "projects": {}
}
~~~

3. Run `python -B memory.py -c local.json help` and check the vault path.
4. Run `python -B install.py local.json`, restart Codex and enter `$obsidian-memory help`.

## Install the browser extension

1. Unzip the extension. In Edge or Chrome, enable developer mode on the extensions page. Select **Load unpacked** and choose the `om-web` folder containing `manifest.json`.
2. Create `00-Inbox/ChatGPT-Web` in your vault. Click the extension icon and grant access to that folder.
3. Refresh ChatGPT, finish a conversation turn and keep the tab visible for about 10 seconds. Look for a new `chat-*.md` file.

**The extension saves conversation text and links.** Pause it separately before opening sensitive chats. Read-only skill requests do not pause capture. The extension cannot read chats directly from the desktop app.

## Uninstall

Run `python -B install.py local.json --remove` in the original skill folder. Notes, configuration and backups remain. Remove the extension separately in your browser.

[Privacy](SECURITY.md) · [Development log in Chinese](docs/DEVELOPMENT.md)

© 2026 zjh989 · [MIT License](LICENSE) · Excludes trademarks, logos and promotional assets.
