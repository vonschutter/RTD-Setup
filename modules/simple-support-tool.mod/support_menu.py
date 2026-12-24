"""Keyboard launcher for RTD Simple Support. Bash owns the menu and all actions."""

import curses
import os
import sys


def choose(screen, host, previous, entries):
    categories = []
    actions = []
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
    try:
        curses.curs_set(0)
    except curses.error:
        pass  # Some SSH terminals cannot hide the cursor.
    normal, accent, selected = 0, curses.A_BOLD, curses.A_REVERSE
    if curses.has_colors() and curses.COLORS >= 8 and curses.COLOR_PAIRS >= 4:
        curses.init_pair(1, curses.COLOR_WHITE, curses.COLOR_BLUE)
        curses.init_pair(2, curses.COLOR_CYAN, curses.COLOR_BLUE)
        curses.init_pair(3, curses.COLOR_BLACK, curses.COLOR_CYAN)
        normal = curses.color_pair(1)
        accent = curses.color_pair(2) | curses.A_BOLD
        selected = curses.color_pair(3) | curses.A_BOLD
    screen.bkgd(" ", normal)

    while True:
        height, width = screen.getmaxyx()
        if height < 12 or width < 40:
            return None  # Let dialog handle very small terminals.
        screen.erase()
        screen.border()
        screen.addnstr(1, 2, "RTD  /  Simple Support", width - 4, curses.A_BOLD)
        screen.addnstr(1, max(26, width - len(host) - 3), host, width - 28, accent)
        for line in (2, height - 3):
            screen.hline(line, 1, curses.ACS_HLINE, width - 2)
            screen.addch(line, 0, curses.ACS_LTEE)
            screen.addch(line, width - 1, curses.ACS_RTEE)

        def pane(left, size, title, labels, index, active):
            screen.addnstr(3, left, title, size, accent)
            capacity = height - 7
            first = max(0, index - capacity + 1)
            for offset, label in enumerate(labels[first:first + capacity]):
                style = normal
                marker = "  "
                if first + offset == index:
                    style = selected if active else accent
                    marker = "› " if active else "· "
                screen.addnstr(4 + offset, left, (marker + label).ljust(size), size, style)

        split = width >= 72
        if split:
            screen.vline(3, 26, curses.ACS_VLINE, height - 6)
            screen.addch(2, 26, curses.ACS_TTEE)
            screen.addch(height - 3, 26, curses.ACS_BTEE)
        if split or not focused:
            pane(2, 23 if split else width - 4, "CATEGORIES", categories, category, not focused)
        if split or focused:
            left = 28 if split else 2
            pane(left, width - left - 2, "ACTIONS" if split else categories[category],
                 [label for _, label in actions[category]], action, focused)
        footer = "↑↓ Move   ←→ Panes   Enter Open   Esc Back   Q Quit"
        if width < len(footer) + 4:
            footer = "↑↓ Move  Enter Open  Esc Back  Q Quit"
        screen.addnstr(height - 2, 2, footer, width - 4, curses.A_BOLD)
        screen.refresh()
        key = screen.getch()
        if key in (ord("q"), ord("Q")):
            return ""
        if key in (27, curses.KEY_LEFT, curses.KEY_BTAB, curses.KEY_BACKSPACE):
            if key == 27 and not focused:
                return ""
            focused = False
        elif key == 9:
            focused = not focused
        elif key == curses.KEY_RIGHT:
            focused = True
        elif key in (10, 13, curses.KEY_ENTER):
            if focused:
                return actions[category][action][0]
            focused = True
        elif key in (curses.KEY_UP, curses.KEY_DOWN, curses.KEY_HOME, curses.KEY_END):
            length = len(actions[category]) if focused else len(categories)
            index = action if focused else category
            if key in (curses.KEY_HOME, curses.KEY_END):
                index = 0 if key == curses.KEY_HOME else length - 1
            else:
                index = (index + (1 if key == curses.KEY_DOWN else -1)) % length
            if focused:
                action = index
            else:
                category, action = index, 0


if __name__ == "__main__":
    os.environ.setdefault("ESCDELAY", "100")
    try:
        choice = curses.wrapper(choose, sys.argv[1], sys.argv[2], sys.argv[3:])
    except (curses.error, UnicodeError):
        choice = None
    if choice is None:
        sys.exit(2)
    # stdout is the terminal; fd 3 is the launcher's selection pipe.
    os.write(3, choice.encode("ascii"))
