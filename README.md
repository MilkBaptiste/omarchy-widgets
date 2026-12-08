# Omarchy widgets

**Nine hand-built desktop widgets for [Omarchy](https://omarchy.org), the Arch Linux and Hyprland desktop setup.**
Written in QML for Quickshell, with small Python helpers behind them. Every widget here is my own work.

Built by Malik Baptiste ([@MilkBaptiste](https://github.com/MilkBaptiste)).

![Top bar](screenshots/top-bar.png)

*The top bar: the news ticker, LLMs and Gigs on the left; Projects, Telegram and CPU/RAM/GPU on the right.*

## At a glance

- **9 plugins**, over 6,000 lines of QML and Python, MIT licensed.
- **One look, one theme.** Colors, sizes and corners come from the active Omarchy theme, so every widget follows whatever theme you switch to.
- **Built for ADHD and dyslexia.** Every panel has a Comfort mode: readable fonts (Atkinson Hyperlegible, Lexend, OpenDyslexic), bigger text, row stripes, a simple view, fewer things competing for attention.
- **Safe by design.** No keys or personal data in the repo. Secrets live in local files with `0600` permissions and are never printed.

## The widgets

| Widget | What it does | Built with |
|---|---|---|
| [`milk.llm-rankings`](#llm-leaderboard-milkllm-rankings) | LLM leaderboard: smartest, cheapest, best value, fastest. | QML, Python, Artificial Analysis API |
| [`milk.gigs`](#gig-board-milkgigs) | A "jobs section of the newspaper" for contract gigs. | QML, local backend |
| [`milk.project-tracker`](#project-tracker-milkproject-tracker) | Projects by stage and health, with a countdown. | QML |
| [`milk.telegram`](#telegram-agents-milktelegram) | Live cards for your Telegram bot chats. | QML, Python (Telethon), ffmpeg |
| [`milk.news`](#news-milknews) | Headline ticker in the bar, news panel on click. | QML, Python, RSS |
| [`milk.ai-usage`](#ai-usage-milkai-usage) | Claude and Codex subscription usage meters. | QML, Python |
| [`milk.system-stats`](#system-stats-milksystem-stats) | CPU, memory and GPU in the bar, with detail panels. | QML, Python, `/proc` and `/sys` |
| [`milk.themes`](#themes-milkthemes) | One-click Omarchy theme switcher. | QML, Omarchy commands |
| [`milk.bar-fit`](#bar-fit-milkbar-fit) | Keeps bar widgets from overlapping on a crowded bar. | QML |

---

### LLM leaderboard (`milk.llm-rankings`)

![LLM leaderboard](screenshots/llm-rankings.png)

Ranks models from Artificial Analysis by **Smartest**, **Cheapest**, **Best value** (IQ points per dollar),
**Fastest** and **Quickest start**. The big card on top is the answer for the view you picked.
Filters are multi-select (reasoning level, minimum IQ, labs), and each lab has its own 8-bit mascot.
Click a column header to sort, click a row to expand it, star a model to pin it.
Also has a **Chart** view and a head-to-head **Compare** view.

**How it's built:** `fetch.py` pulls from the official Artificial Analysis free API into a local cache.
The free tier allows 100 requests a day, so the script keeps its own daily budget: automatic refreshes stop at 90 a day
so the manual Refresh button keeps working up to 98. It uses file locking (`fcntl`) so two refreshes can't collide,
and skips a refresh if the cache is still fresh. `make_mascots.py` generates the pixel-art lab mascots.
`setup-key.py` walks you through adding your free API key. The widget is about 1,200 lines of QML.

### Gig board (`milk.gigs`)

![Gig board](screenshots/gigs.png)

Contract and freelance gigs from several boards in one list, each rated out of 10 for fit.
Category tabs (AI, Integrations, Apps, Web, Video, Design, On-site), a star to save,
and a **NEW** tag on anything you haven't seen. Each card shows how you'd apply
(email or on the site) before you click. The bar button shows the NEW count.

**How it's built:** QML panel (about 700 lines) that reads a local gig-board backend (not included in this repo).
Links open with `xdg-open`, and it checks installed fonts with `fc-list` for Comfort mode.

### Project tracker (`milk.project-tracker`)

![Project tracker](screenshots/project-tracker.png)

*Screenshot uses demo data.*

The headline card says what matters right now, next to a countdown to your target date.
Below it: what's coming up, a status bar, then every project with its **next step** and its health
(Moving, Stuck, Parked, New, Done). Filter by status and by group (Money, Engine, Bets, Garage, Graveyard).
Your edits, ticks and notes are saved locally and survive data refreshes.

**How it's built:** pure QML (about 500 lines) with a reusable `Field` text-input component and the shared theme components.

### Telegram agents (`milk.telegram`)

![Telegram agents](screenshots/telegram.png)

*Screenshot uses demo data.*

One card per bot in a Telegram folder, newest first, with unread counts and pinned chats on top.
Reply in place, hold to dictate a voice reply, play voice notes, or jump to the chat in the Telegram app.
Live connection with a cached last state, so the panel is never empty.

**How it's built:** `tg.py` is a long-running Python daemon (Telethon) that talks to the QML widget over stdin and stdout,
one JSON object per line. The widget sends commands (watch a chat, send a message, download audio) and the daemon streams back snapshots.
Nothing is ever sent unless you typed it and pressed Send, and chats are only marked read while you have them open.
Credentials live in `~/.config/omarchy/credentials/` with `0600` permissions. `media.sh` and ffmpeg handle voice notes.
You need your own Telegram API login.

### News (`milk.news`)

![News panel](screenshots/news.png)

A headline ticker in the bar, and a news panel on click with tabs (World, Geo, Tech, Markets).
Each story has a thumbnail, a short summary, the source, its age, and a severity mark.
Keyboard driven: `j`/`k` to move, `h`/`l` to switch tabs, Enter to open. RSS only, no API keys.

**How it's built:** `fetch.py` reads every feed listed in `feeds.json` in parallel (`ThreadPoolExecutor`), parses the XML with the
standard library, merges and de-duplicates, and caches the result. When a feed has no picture it fetches the article's
`og:image`. Top-severity items raise a desktop notification through `notify-send`. Feeds are plain config, so adding a source is one JSON entry.

### AI usage (`milk.ai-usage`)

![AI usage meters](screenshots/ai-usage.png)

Claude and Codex subscription usage as two small meters in the bar (5-hour and weekly windows).
Hover for the exact numbers and when each limit resets. Refreshes every 2 minutes.

**How it's built:** `usage.py` asks the local Codex app-server for its rate limits (JSON over a subprocess pipe with a timeout)
and queries Anthropic's usage endpoint for Claude. It never writes or prints credentials, caches results in a `0700` folder,
and uses file locking so overlapping refreshes don't double up.

### System stats (`milk.system-stats`)

![System stats](screenshots/system-stats.png)

CPU, RAM and GPU readouts in the bar. Click one for a detail panel (Tab switches between them),
with a button that opens the system monitor (btop).

**How it's built:** `stats.py` reads `/proc/stat`, `/proc/meminfo`, `/proc/cpuinfo` and Intel GPU frequency counters under `/sys`
directly. No elevated privileges and no background daemon. A QML timer samples it and works out CPU usage from the change between ticks.

### Themes (`milk.themes`)

![Theme switcher](screenshots/themes.png)

One square button in the bar. Left click opens Omarchy's theme switcher (preview
thumbnails, type to filter, Enter to apply). Right click opens the background switcher for the current theme.

**How it's built:** a 29-line QML widget that calls Omarchy's own `omarchy-theme-switcher` and `omarchy-theme-bg-switcher`.

### Bar fit (`milk.bar-fit`)

*No dedicated screenshot yet. The collapse arrows are visible next to the news ticker in the top bar screenshot.*

No panel of its own. It watches the bar, and when it gets too crowded it collapses the long text widgets
(the news ticker and the AI usage meters) so nothing overlaps. Each of those has its own ◂/▸ arrow.

**How it's built:** any bar widget that declares a `fitCompact` property can be collapsed. Bar Fit measures each widget's full and
compact width, then collapses whichever widget frees the most room, so decisions come from measured sizes and not guesses.
A button collapses or expands everything at once, and a `milk-bar-collapse` command does the same.

## Install

Each folder is a self-contained Omarchy shell plugin (the shared `Chip`, `T` and `Mascot` components are
copied into every folder).

```bash
git clone https://github.com/MilkBaptiste/omarchy-widgets
cp -r omarchy-widgets/milk.llm-rankings ~/.config/omarchy/plugins/
omarchy plugin enable milk.llm-rankings
omarchy-restart-shell
```

Some widgets need their own data source. Check the README inside each folder:
`milk.telegram` needs your own Telegram API login, `milk.gigs` reads a local gig-board backend,
`milk.llm-rankings` needs a free Artificial Analysis API key (it walks you through setup).
No keys or personal data are stored in this repo.

## Skills this project shows

- **Linux desktop customization:** building plugins for Omarchy (Arch Linux, Hyprland) on Quickshell, with theme-aware styling.
- **QML and Qt Quick:** large reactive UIs (the biggest panel is about 1,200 lines), custom components, timers, keyboard navigation.
- **Python scripting:** concurrent fetching, RSS parsing, API clients, caching, a Telethon daemon.
- **Linux internals:** reading `/proc` and `/sys` for live system stats without root.
- **Process and IPC design:** QML talking to Python helpers over pipes, JSON line protocols, long-running daemons.
- **Reliability:** local caches so the last good data stays on screen, request budgeting against API limits, file locks.
- **Security habits:** secrets kept out of the repo, `0600` and `0700` permissions, tools that never print credentials, nothing sent without a click.
- **Accessibility:** ADHD and dyslexia friendly Comfort mode, state shown by more than color, no flashing or auto-scrolling.
- **Shell tooling:** `fc-list`, `xdg-open`, `notify-send`, `wl-copy`, `ffmpeg`, btop, and Omarchy's own commands.

## Design rules

- Colors, sizes and corners come from the active Omarchy theme. Nothing is hardcoded.
- Buttons show state with check marks, bold text and borders, never by color alone.
- No auto-scrolling, flashing or moving text in panels. Click a row to expand it inline (no pop-up dialogs).
- Data is cached in `~/.cache/<widget>/`. The last good data stays on screen if a fetch fails.

## Project structure

```
omarchy-widgets/
├── milk.ai-usage/         usage meters (Widget.qml, UsageWidget.qml, usage.py)
├── milk.bar-fit/          overlap manager (Widget.qml)
├── milk.gigs/             gig board (Widget.qml, mascots/)
├── milk.llm-rankings/     leaderboard (Widget.qml, fetch.py, labs.json, setup-key.py, make_mascots.py)
├── milk.news/             ticker and panel (Widget.qml, fetch.py, feeds.json)
├── milk.project-tracker/  project board (Widget.qml, Field.qml)
├── milk.system-stats/     CPU/RAM/GPU (Widget.qml, stats.py)
├── milk.telegram/         bot chats (Widget.qml, tg.py, media.sh, Avatar.qml)
├── milk.themes/           theme button (Widget.qml)
├── screenshots/           images used in this README
├── tools/                 repo maintenance scripts (see below)
└── LICENSE                MIT
```

Every plugin folder has a `manifest.json` (id, version, bar section) and a `Widget.qml` entry point.

## Maintenance

`tools/readme-sync-proposal.py` lists commits from the last 7 days and any `milk.*` widget folder that the README
does not mention yet, then prints a proposed README update. It only proposes; nothing is edited automatically.

```bash
python3 tools/readme-sync-proposal.py --days 7
```

## License

MIT. See [LICENSE](LICENSE).
