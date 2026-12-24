"""RTD terminal views. Bash supplies the catalog, widget data and all workers."""

import curses
import errno
import os
import pty
import re
import select
import socket
import sys
import textwrap
import unicodedata


ENTER = (10, 13, curses.KEY_ENTER)
BACK = (27, curses.KEY_LEFT, curses.KEY_BACKSPACE, 127, 8)
ANSI = re.compile(r"\x1b\[[0-?]*[ -/]*[@-~]|\\Z[0-9bnrBuUR]")

# Short contextual hints for the focused row, not a second list of actions.
HINTS = {
    "info": "Inspect hardware, storage, network location and operating system details.",
    "monitor": "Launch a live monitor or follow the kernel and system logs.",
    "services": "Inspect status, start or stop services and change their boot settings.",
    "users": "Find a local account, view its groups, change its password or delete it.",
    "groups": "Review explicit and primary group members or delete a local group.",
    "new_user": "Create a local account with a home directory.",
    "new_group": "Create a local group on this host.",
    "packages": "Search the package catalog, inspect details, install or remove software.",
    "update": "Choose which package sources to update and review the results.",
    "update_all": "Run all available software updates on this host.",
    "terminal": "Choose command-line programs to install.",
    "ppa": "Inspect packages from Ubuntu personal package archives.",
    "cleanup": "Review the cleanup prompt before removing unused repositories.",
    "fonts": "Remove font packages listed in the RTD configuration.",
    "upgrade": "An operating system upgrade can interrupt SSH and restart the host.",
    "password": "Follow the system password prompts. Your input stays hidden.",
    "breach": "Check a proposed password against the online breach database.",
    "disk_key": "Select a LUKS device and change its unlock passphrase.",
    "vms": "Open the RTD VM Tool for deployment, templates and maintenance.",
    "server": "Choose a server operating system for an installation image.",
    "desktop": "Choose a desktop operating system for an installation image.",
    "reconnect": "Learn how to rejoin your running session after a disconnect.",
    "about": "View the tool version, startup options and session information.",
}


def clean(text):
    return ANSI.sub("", text).replace(r"\n", "\n").expandtabs(4)


def fit(text, width):
    """Clip by terminal cells, keeping double-width glyphs off the border."""
    result = []
    for char in text:
        if not char.isprintable():
            char = " "
        width -= 2 if unicodedata.east_asian_width(char) in "WF" else 1
        if width < 0:
            break
        result.append(char)
    return "".join(result)


def move(key, index, length, page):
    if key == curses.KEY_HOME:
        return 0
    if key == curses.KEY_END:
        return length - 1
    step = {curses.KEY_UP: -1, curses.KEY_DOWN: 1,
            curses.KEY_PPAGE: -page, curses.KEY_NPAGE: page}.get(key, 0)
    return max(0, min(length - 1, index + step))


class Terminal:
    def __init__(self, screen):
        self.screen = screen
        self.host = socket.gethostname()
        try:
            curses.curs_set(0)
        except curses.error:
            pass
        self.body, self.dim, self.accent = 0, curses.A_DIM, curses.A_BOLD
        self.active, self.pinned, self.banner = curses.A_REVERSE, curses.A_BOLD, curses.A_REVERSE
        if curses.has_colors() and curses.COLORS >= 8 and curses.COLOR_PAIRS >= 7:
            # Navy background, slate panels, mint focus. Keep a high-contrast
            # palette for the eight colours available in older screen sessions.
            palette = ([(253, 234), (246, 234), (80, 234), (233, 80), (123, 24), (231, 24)]
                       if curses.COLORS >= 256 else
                       [(7, 0), (7, 0), (6, 0), (0, 6), (6, 4), (7, 4)])
            for number, (fg, bg) in enumerate(palette, 1):
                curses.init_pair(number, fg, bg)
            self.body, self.dim, self.accent, self.active, self.pinned, self.banner = (
                curses.color_pair(i) for i in range(1, 7))
        screen.bkgd(" ", self.body)

    def put(self, y, x, text, style=0, width=None):
        h, w = self.screen.getmaxyx()
        if y >= h or x >= w or y < 0:
            return
        size = min(w - x, width if width is not None else w - x)
        if size > 0:
            try:
                self.screen.addstr(y, x, fit(text, size), style)
            except curses.error:
                pass  # The window may have resized between getmaxyx and addstr.

    def bar(self, y, x, width, text, style):
        self.put(y, x, " " * width, style)
        self.put(y, x, text, style, width)

    def frame(self, title, hints):
        screen = self.screen
        self.h, self.w = screen.getmaxyx()
        screen.erase()
        self.left = max(0, (self.w - 112) // 2)
        self.width = min(112, self.w)
        self.bottom = self.h - 3
        self.bar(0, 0, self.w, "", self.banner)
        self.put(0, self.left + 2, "RTD  /  Simple Support", self.banner | curses.A_BOLD)
        host = self.host[:max(0, self.width - 30)]
        self.put(0, self.left + self.width - len(host) - 2, host, self.banner)
        self.put(2, self.left + 2, title, self.accent | curses.A_BOLD, self.width - 4)
        self.put(self.h - 2, self.left + 2, "─" * (self.width - 4), self.dim)
        self.put(self.h - 1, self.left + 2, hints, self.dim, self.width - 4)

    def rows(self, labels, index, left, width, top=4, focus=True):
        capacity = max(1, self.bottom - top)
        first = max(0, min(index - capacity // 2, len(labels) - capacity))
        for i in range(first, min(first + capacity, len(labels))):
            selected = i == index
            style = (self.active | curses.A_BOLD if focus else self.pinned) if selected else self.body
            mark = " › " if selected and focus else " · " if selected else "   "
            self.bar(top + i - first, left, width, mark + labels[i], style)
        if len(labels) > capacity:
            self.put(self.bottom, left, f"   {index + 1} / {len(labels)}", self.dim)
        return capacity

    def home(self, previous, entries):
        categories, actions = [], []
        category = action = 0
        for tag, label in zip(entries[::2], entries[1::2]):
            if tag.startswith("@"):
                categories.append(label)
                actions.append([])
            else:
                if tag == previous:
                    category, action = len(categories) - 1, len(actions[-1])
                actions[-1].append((tag, label))
        focused = bool(previous)
        while True:
            wide = self.screen.getmaxyx()[1] >= 72
            self.frame("CATEGORIES" if wide or not focused else categories[category],
                       "↑↓ Move    ←→ / Tab Switch pane    Enter Open    Esc Back    Q Quit"
                       if wide else "↑↓ Move  Enter Open  Esc Back  Q Quit")
            left = self.left + 2
            if wide:
                self.put(2, left + 27, f"ACTIONS  /  {len(actions[category])}", self.accent | curses.A_BOLD)
                for y in range(2, self.bottom - 2 if self.h >= 18 else self.bottom + 1):
                    self.put(y, left + 24, "│", self.dim)
            if wide or not focused:
                page = self.rows(categories, category, left, 22 if wide else self.width - 4, focus=not focused)
            if wide or focused:
                offset = 27 if wide else 0
                page = self.rows([label for _, label in actions[category]], action,
                                 left + offset, self.width - offset - 4, focus=focused)
                if self.h >= 18:
                    hint = HINTS.get(actions[category][action][0], "")
                    for i, line in enumerate(textwrap.wrap(hint, self.width - 6)[:2]):
                        self.put(self.bottom - 1 + i, left + 1, line, self.accent)
            key = self.screen.getch()
            if key in (ord("q"), ord("Q")) or (key == 27 and not focused):
                return ""
            if key in BACK or key == curses.KEY_BTAB:
                focused = False
            elif key == 9:
                focused = not focused
            elif key == curses.KEY_RIGHT:
                focused = True
            elif key in ENTER:
                if focused:
                    return actions[category][action][0]
                focused = True
            elif focused:
                action = move(key, action, len(actions[category]), page)
            else:
                new = move(key, category, len(categories), page)
                if new != category:
                    category, action = new, 0

    def message(self, text, top=4):
        lines = []
        for line in text.splitlines():
            lines.extend(textwrap.wrap(line, max(1, self.width - 6), replace_whitespace=False) or [""])
        for line in lines[:max(1, self.bottom - top - 1)]:
            self.put(top, self.left + 3, line)
            top += 1
        return top + 1

    def menu(self, title, prompt, items, default, checklist=False, separate=False):
        if not items:
            return None
        index = next((i for i, item in enumerate(items) if item[0] == default), 0)
        checked = {i for i, item in enumerate(items) if item[2]}
        browser = items[0][0] == "/filter"
        if browser:
            prompt = ""
        while True:
            hints = "↑↓ Move  Enter Open  Esc Back  PgUp/PgDn Scroll"
            if browser:
                hints = "/ Filter  Enter Open  Esc Back  PgUp/PgDn Scroll"
            if checklist:
                hints = f"Space Toggle  Enter Apply  Esc Back   {len(checked)} selected"
            self.frame(title, hints)
            top = self.message(prompt) if prompt else 4
            labels = [("◆  " if i in checked else "◇  ") + label if checklist else label
                      for i, (_, label, _) in enumerate(items)]
            page = self.rows(labels, index, self.left + 2, self.width - 4, top)
            key = self.screen.getch()
            if key in BACK or key == ord("q"):
                return None
            if browser and key == ord("/"):
                return "/filter"
            if key in ENTER or (key == curses.KEY_RIGHT and not checklist):
                if not checklist:
                    return items[index][0]
                tags = [items[i][0] for i in sorted(checked)]
                return "\n".join(tags) if separate else " ".join(f'"{tag}"' for tag in tags)
            if key == 32 and checklist:
                checked.symmetric_difference_update([index])
            elif 48 <= key <= 57:
                index = next((i for i, item in enumerate(items) if item[0] == chr(key)), index)
            else:
                index = move(key, index, len(items), page)

    def field(self, title, prompt, value="", secret=False):
        cursor = len(value)
        while True:
            self.frame(title, "Enter Accept    Esc Cancel    Ctrl-U Clear")
            y = self.message(prompt)
            width = max(1, self.width - 8)
            start = max(0, cursor - width + 1)
            visible = "•" * len(value) if secret else value
            self.bar(y, self.left + 2, self.width - 4, "  " + visible[start:start + width], self.pinned)
            self.put(y, self.left + 4 + cursor - start, (visible + " ")[cursor], self.active)
            key = self.screen.get_wch()
            if key == "\x1b":
                return None
            if key in ("\r", "\n", curses.KEY_ENTER):
                return value
            if key in (curses.KEY_BACKSPACE, "\b", "\x7f") and cursor:
                value = value[:cursor - 1] + value[cursor:]
                cursor -= 1
            elif key == curses.KEY_DC:
                value = value[:cursor] + value[cursor + 1:]
            elif key == "\x15":
                value, cursor = "", 0
            elif key in (curses.KEY_LEFT, curses.KEY_RIGHT):
                cursor = max(0, min(len(value), cursor + (1 if key == curses.KEY_RIGHT else -1)))
            elif key in (curses.KEY_HOME, curses.KEY_END):
                cursor = 0 if key == curses.KEY_HOME else len(value)
            elif isinstance(key, str) and key.isprintable():
                value = value[:cursor] + key + value[cursor:]
                cursor += 1

    def confirm(self, title, prompt, yes, no):
        accept = False
        top = 0
        while True:
            self.frame(title, "←→ Choose   Enter Confirm   Esc Cancel")
            lines = textwrap.wrap(prompt, max(1, self.width - 6))
            page = max(1, self.bottom - 5)
            top = min(top, max(0, len(lines) - page))
            for i, line in enumerate(lines[top:top + page]):
                self.put(4 + i, self.left + 3, line)
            y = min(self.bottom, 5 + len(lines))
            if len(lines) > page:
                self.put(3, self.left + 3, f"↑↓ Scroll   {top + 1}–{top + page} / {len(lines)}", self.dim)
            size = max(1, (self.width - 6) // 2)
            for i, label in enumerate((no, yes)):
                self.bar(y, self.left + 2 + i * (size + 2), size,
                         label.center(size), self.active if i == accept else self.pinned)
            key = self.screen.getch()
            if key in (27, ord("n"), ord("N")):
                return None
            if key in ENTER:
                return "" if accept else None
            if key in (9, curses.KEY_LEFT, curses.KEY_RIGHT, 32):
                accept = not accept
            else:
                top = move(key, top, max(1, len(lines) - page + 1), page)

    def view(self, title, text, wrap=True):
        top = offset = 0
        source = text.splitlines() or ["No output."]
        while True:
            self.frame(title, "↑↓ Scroll   PgUp/PgDn Page   ←→ Pan   Enter Back")
            width = max(1, self.width - 4)
            page = max(1, self.bottom - 4)
            lines = ([part for line in source for part in (textwrap.wrap(line, width) or [""])]
                     if wrap else source)
            top = min(top, max(0, len(lines) - page))
            for i, line in enumerate(lines[top:top + page]):
                self.put(4 + i, self.left + 2, line[offset:], self.body, width)
            self.put(self.bottom, self.left + 2, f"{top + 1}–{min(top + page, len(lines))} / {len(lines)}", self.dim)
            key = self.screen.getch()
            if key in ENTER or key in (27, ord("q"), curses.KEY_BACKSPACE):
                return ""
            if key == curses.KEY_RIGHT and any(len(line) > offset + width for line in lines):
                offset += min(12, width)
            elif key == curses.KEY_LEFT:
                offset = max(0, offset - min(12, width))
            else:
                top = move(key, top, max(1, len(lines) - page + 1), page)

    def console(self, title, command):
        """Render a line-oriented native command; its own PTY controls echo."""
        pid, master = pty.fork()
        if not pid:
            try:
                os.environ.update(TERM="dumb", PAGER="cat", DEBIAN_FRONTEND="readline")
                os.execvp(command[0], command)
            except OSError as error:
                print(error, file=sys.stderr)
                os._exit(127)
        try:
            curses.raw()
            self.stream(title, master, "--console")
        finally:
            curses.noraw()
            os.close(master)
            _, status = os.waitpid(pid, 0)
        code = os.WEXITSTATUS(status) if os.WIFEXITED(status) else 128 + os.WTERMSIG(status)
        self.view(f"{title}  ·  Exit {code}", self.transcript, False)
        return code

    def stream(self, title, source, kind):
        """Show streamed Bash output without consuming keyboard input as data."""
        data = bytearray()
        interactive = kind == "--console"
        self.screen.timeout(0)
        while True:
            hints = "Enter Reply    Ctrl-C Interrupt" if interactive else "Working…"
            self.frame(title, "Esc Stop following" if kind == "--follow" else hints)
            lines = clean(data[-16384:].decode(errors="replace")).splitlines()
            if kind == "--gauge":
                numbers = [int(s) for s in lines if s.isdecimal() and len(s) <= 3]
                percent = min(100, numbers[-1]) if numbers else 0
                size = max(1, self.width - 12)
                done = size * percent // 100
                self.put(4, self.left + 2, "━" * done + "─" * (size - done) + f"  {percent}%", self.accent)
                lines = [s for s in lines if s != "XXX" and not s.isdecimal()][-1:]
            for i, line in enumerate(lines[-max(1, self.bottom - 5):]):
                self.put(i + 5, self.left + 2, line, self.body, self.width - 4)
            self.screen.refresh()
            if not interactive and self.screen.getch() in (27, ord("q")) and kind == "--follow":
                return ""
            ready = select.select([source, 0] if interactive else [source], [], [], 0.15)[0]
            if source in ready:
                try:
                    chunk = os.read(source, 65536)
                except OSError as error:
                    if interactive and error.errno == errno.EIO:
                        break  # Linux signals PTY closure with EIO.
                    raise
                if not chunk:
                    break
                data.extend(chunk)
                if kind != "--programbox" and len(data) > 262144:
                    del data[:-262144]
            if 0 in ready:
                os.write(source, os.read(0, 4096))
        self.screen.timeout(-1)
        if interactive:
            self.transcript = clean(data.decode(errors="replace"))
        if kind == "--programbox":
            return self.view(title, clean(data.decode(errors="replace")), False)
        return ""


# Accept the widget conventions used by the shared RTD Bash library. This is
# a renderer, never a command interpreter. Unknown requests fail closed.
WIDGETS = {"--menu", "--checklist", "--inputbox", "--passwordbox", "--yesno",
           "--msgbox", "--textbox", "--mixedform", "--form", "--progressbox",
           "--programbox", "--gauge", "--follow", "--infobox", "--radiolist",
           "--fselect", "--dselect"}


def widget(ui, args, source):
    pos = next(i for i, arg in enumerate(args) if arg in WIDGETS)
    options = args[:pos]
    kind, text = args[pos:pos + 2]
    rest = args[pos + 4:]  # height/width come from the live terminal

    def option(flag, fallback=""):
        return options[options.index(flag) + 1] if flag in options else fallback

    title = clean(option("--title")) or "Simple Support"
    if kind == "--textbox":
        with open(text, encoding="utf-8", errors="replace") as report:
            return ui.view(title, ANSI.sub("", report.read()).expandtabs(4), False)
    text = clean(text)
    if kind in ("--progressbox", "--programbox", "--gauge", "--follow"):
        return ui.stream(text or title, source, kind)
    if kind == "--msgbox":
        return ui.view(title, text, "--no-collapse" not in options)
    if kind == "--infobox":
        ui.frame(title, "Working…")
        ui.message(text)
        ui.screen.refresh()
        return ""
    if kind == "--yesno":
        return ui.confirm(title, text, option("--yes-button", "Yes"), option("--no-button", "No"))
    if kind in ("--fselect", "--dselect"):
        return ui.field(title, "File path:" if kind == "--fselect" else "Directory:", text)
    if kind in ("--inputbox", "--passwordbox"):
        initial = rest[0] if rest and not rest[0].startswith("--") else ""
        return ui.field(title, text, initial, kind == "--passwordbox")
    if kind in ("--mixedform", "--form"):
        step = 9 if kind == "--mixedform" else 8
        values = []
        for i in range(1, len(rest), step):
            secret = step == 9 and int(rest[i + 8]) & 1
            value = ui.field(title, text + "\n" + rest[i], rest[i + 3], secret)
            if value is None:
                return None
            values.append(value)
        return "\n".join(values)
    checklist = kind == "--checklist"
    step = 3 if checklist or kind == "--radiolist" else 2
    default = option("--default-item")
    items = []
    for i in range(1, len(rest), step):
        tag, label = rest[i:i + 2]
        if kind == "--radiolist" and rest[i + 2].lower() == "on" and not default:
            default = tag
        prefix = f"{tag:>2}   " if tag.isdecimal() and "--no-tags" not in options else ""
        items.append((tag, prefix + clean(label), checklist and rest[i + 2].lower() == "on"))
    return ui.menu(title, text, items, default, checklist, "--separate-output" in options)


def main(args):
    os.environ.setdefault("ESCDELAY", "100")
    mode, args = args[0], args[1:]
    # Bash captures different descriptors for legacy selectors and may pipe
    # progress into stdin. Reserve those descriptors before attaching curses.
    output = 2
    options = args[:next(i for i, arg in enumerate(args) if arg in WIDGETS)] if mode == "--widget" else []
    if mode == "--home" or "--stdout" in options:
        output = 1
    elif "--output-fd" in options:
        output = int(options[options.index("--output-fd") + 1])
    target = os.dup(output)
    source = os.dup(0)
    tty = os.open("/dev/tty", os.O_RDWR)
    os.dup2(tty, 0)
    os.dup2(tty, 1)
    os.close(tty)
    if mode == "--probe":
        curses.setupterm()
        size = os.get_terminal_size()
        return int(not curses.tigetstr("cup") or size.lines < 10 or size.columns < 36)

    def render(screen):
        ui = Terminal(screen)
        if mode == "--home":
            return ui.home(args[0], args[1:])
        if mode == "--console":
            return ui.console(args[0], args[1:])
        return widget(ui, args, source)

    result = curses.wrapper(render)
    if mode == "--console":
        return result
    if result is None:
        return 1
    if result:
        with os.fdopen(target, "wb") as stream:
            stream.write(result.encode())
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except KeyboardInterrupt:
        sys.exit(1)
    except (OSError, curses.error, UnicodeError, StopIteration, ValueError, IndexError) as error:
        if sys.argv[1:2] != ["--probe"]:
            print(f"Simple Support: cannot display terminal view: {error}", file=sys.stderr)
        sys.exit(2)
