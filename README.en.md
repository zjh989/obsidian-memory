# Obsidian Memory

A Windows skill for keeping project notes in an Obsidian vault. Ask your agent to record the version, evidence, tests and open questions. In a later session, ask it to retrieve the relevant note and distinguish verified results from pending work.

[中文](README.md) · [Privacy](SECURITY.md) · [Development log in Chinese](docs/DEVELOPMENT.md)

## Install

Use Python 3.11+ and a local skill host. Start with an empty vault initialized by Obsidian. In skills/obsidian-memory, copy example.json to local.json on first use. Set vault, state and projects.demo to absolute paths. Keep state outside the vault. Use an empty projects object if project tracking is unnecessary.

~~~powershell
python -B memory.py -c local.json help
python -B memory.py -c local.json probe
python -B install.py local.json
~~~

Verify the vault path before the probe, which creates, reads and removes a temporary file. Restart your host. Try `$obsidian-memory search my project, read only`. The instructions and generated headings are primarily Chinese. Run `python -B tests.py -v` for isolated tests. Uninstall from the original source directory with `python -B install.py local.json --remove`. Notes and configuration remain.

## Optional browser capture

Load om-web as an unpacked extension in Edge or Chrome. Grant access only to a dedicated folder named ChatGPT-Web. Once enabled, it can save sensitive text and links from visible ChatGPT conversations. Pause it separately before opening private chats. Reload existing tabs after installation. A successful folder probe alone does not confirm message capture. The extension does not read the desktop app or backfill unopened chats.

## License

Copyright (c) 2026 zjh989

The skill, browser extension, tests and accompanying documentation are available under the [MIT License](LICENSE). Commercial use, modification and redistribution are permitted. Include the copyright and permission notices in all copies or substantial portions of the software. Project trademarks, logos and promotional assets are excluded.
