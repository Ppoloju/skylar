#!/usr/bin/env python
"""Sky on the desktop: a small sprite in a borderless, always-on-top window.

Not an app window: no title bar, no taskbar button, a transparent background
and a little cloud you can drag anywhere on the screen. It talks to the same
local API the page does, so the sitting or "can't reach the API" status is
real. The sprite is drawn in code tonight; Phase 6B will replace it with the
Figma art. `packages/presence` decides what it does, this file only draws it.

    uv run python scripts/companion.py           # full desktop app
    uv run python scripts/companion.py --self-test  # draw a few frames, exit
"""

from __future__ import annotations

import argparse
import math
import random
import sys
import threading
import time
import tkinter as tk
import webbrowser
from urllib.request import Request, urlopen

from core.config import Settings
from presence import Frame, Presence, approach, wander_target

TRANSPARENT_COLOR = "#010203"
CLOUD = "#e8eeff"
CLOUD_SHADE = "#c3cdf0"
INK = "#1d2333"
CHEEK = "#f7b8c8"
TEXT_COLOR = "#8b93a8"

SIZE = 200
HEIGHT = 190
TICK_MS = 50


def _dpi_aware() -> None:
    """So 1 px is 1 px, not 1.25 px, on a high-DPI Windows desktop."""
    try:
        from ctypes import windll

        windll.shcore.SetProcessDpiAwareness(1)
    except (AttributeError, OSError):
        pass


class Companion:
    """The sprite, its frame clock, and the little menu you can right-click."""

    def __init__(self, root: tk.Tk, settings: Settings) -> None:
        self.root = root
        self.presence = Presence()
        self.rng = random.Random()
        self.running = True
        self.in_drag = False
        self.last_click = 0.0

        centre_x = (root.winfo_screenwidth() - SIZE) // 2
        centre_y = (root.winfo_screenheight() - HEIGHT) // 2
        self.cursor = (centre_x, centre_y)
        self.target = (centre_x, centre_y)
        self.wander_at = time.monotonic() + self.rng.uniform(6.0, 14.0)
        self._poll_thread = threading.Thread(target=self._poll_health, daemon=True)

        self._build()
        self._draw(self.presence.tick(0.05))

    def _build(self) -> None:
        root = self.root
        root.overrideredirect(True)
        root.attributes("-topmost", True)
        root.attributes("-transparentcolor", TRANSPARENT_COLOR)
        root.config(bg=TRANSPARENT_COLOR)
        root.geometry(f"{SIZE}x{HEIGHT}+{self.cursor[0]}+{self.cursor[1]}")

        self.canvas = tk.Canvas(
            root,
            width=SIZE,
            height=HEIGHT,
            bg=TRANSPARENT_COLOR,
            highlightthickness=0,
            takefocus=0,
        )
        self.canvas.pack(fill="both", expand=True)

        self.canvas.bind("<ButtonPress-1>", self._grab)
        self.canvas.bind("<B1-Motion>", self._drag)
        self.canvas.bind("<ButtonRelease-1>", self._release)
        self.canvas.bind("<Double-Button-1>", self._open_chat)
        self.canvas.bind("<Button-3>", self._menu)
        root.bind("<Escape>", self._quit)

        _menu = tk.Menu(root, tearoff=0, bg=TRANSPARENT_COLOR)
        _menu.add_command(label="Open chat", command=self._open_chat)
        _menu.add_command(label="Sleep", command=lambda: self.presence.set_mood("asleep"))
        _menu.add_command(label="Wake", command=lambda: self.presence.set_mood("idle"))
        _menu.add_separator()
        _menu.add_command(label="Quit", command=self._quit)
        self.menu = _menu

    def _draw(self, frame: Frame) -> None:
        self.canvas.delete("all")
        centre_x = SIZE / 2
        base_y = HEIGHT / 2 + frame.bob + 6.0

        # cloud body
        self.canvas.create_oval(26, 56, 174, 164, outline="", fill=CLOUD)
        self.canvas.create_oval(42, 72, 158, 170, outline="", fill=CLOUD)
        self.canvas.create_oval(50, 64, 108, 140, outline="", fill=CLOUD)
        self.canvas.create_oval(92, 66, 150, 140, outline="", fill=CLOUD)
        self.canvas.create_oval(104, 72, 156, 132, outline="", fill=CLOUD)

        # shadow
        self.canvas.create_oval(20, 150, 180, 176, outline="", fill=CLOUD_SHADE)

        # eyes
        eye_y = base_y - 6.0
        left_x = centre_x - 16.0
        right_x = centre_x + 16.0
        eye_height = 12.0 * (1 - frame.blink)
        if eye_height > 1.0:
            self.canvas.create_oval(
                left_x - 5.0,
                eye_y - eye_height / 2.0,
                left_x + 5.0,
                eye_y + eye_height / 2.0,
                outline="",
                fill=INK,
            )
            self.canvas.create_oval(
                right_x - 5.0,
                eye_y - eye_height / 2.0,
                right_x + 5.0,
                eye_y + eye_height / 2.0,
                outline="",
                fill=INK,
            )
        else:
            self.canvas.create_line(
                left_x - 5.0,
                eye_y,
                left_x + 5.0,
                eye_y,
                fill=INK,
                width=2.0,
            )
            self.canvas.create_line(
                right_x - 5.0,
                eye_y,
                right_x + 5.0,
                eye_y,
                fill=INK,
                width=2.0,
            )

        # mouth
        mouth_y = base_y + 10.0
        mouth_open = 6.0
        if frame.mood == "speaking":
            mouth_open = 7.0 + 4.0 * self._speech_bob(frame)
        self.canvas.create_oval(
            centre_x - 9.0,
            mouth_y - mouth_open,
            centre_x + 9.0,
            mouth_y + mouth_open,
            outline=INK,
            fill="",
        )

        # cheeks (only face-pass moods)
        if frame.mood not in ("asleep", "sorry"):
            self.canvas.create_oval(
                centre_x - 22.0 - 2.0,
                base_y + 4.0,
                centre_x - 16.0 + 2.0,
                base_y + 10.0 + 2.0,
                outline="",
                fill=CHEEK,
            )
            self.canvas.create_oval(
                centre_x + 16.0 - 2.0,
                base_y + 4.0,
                centre_x + 22.0 + 2.0,
                base_y + 10.0 + 2.0,
                outline="",
                fill=CHEEK,
            )

        # words
        self.canvas.create_text(
            SIZE / 2,
            174.0,
            justify="center",
            fill=TEXT_COLOR,
            anchor="s",
            text=frame.label,
        )

    def _speech_bob(self, frame: Frame) -> float:
        m = math.sin(frame.clock * 12.0)
        return max(0.0, (m + 1.0) / 2.0)

    def _move(self, x: int, y: int) -> None:
        self.root.geometry(f"+{x}+{y}")
        self.cursor = (x, y)

    def _grab(self, _event: tk.Event) -> None:
        self.in_drag = True
        self._move(self.cursor[0], self.cursor[1])

    def _drag(self, event: tk.Event) -> None:
        self._move(event.x_root, event.y_root)

    def _release(self, _event: tk.Event) -> None:
        self.in_drag = False

    def _menu(self, event: tk.Event) -> None:
        self.menu.tk_popup(event.x_root, event.y_root)

    def _open_chat(self) -> None:
        webbrowser.open("http://127.0.0.1:8000")

    def _quit(self, _event: tk.Event | None = None) -> None:
        self.running = False
        self._poll_thread.join(timeout=0.5)
        self.root.destroy()

    def _poll_health(self) -> None:
        url = "http://127.0.0.1:8000/health"
        request = Request(url, headers={"Accept": "application/json"})
        while self.running:
            time.sleep(4.0)
            if not self.running:
                break
            try:
                with urlopen(request, timeout=2.0) as response:
                    response.read()  # live API
                    self.root.after(0, self.presence.set_mood, "idle")
            except (OSError, ValueError, AssertionError):
                pass
            else:
                continue
            self.root.after(0, self.presence.set_mood, "sorry")
        self.running = False

    def _tick(self) -> None:
        if self.running and not self.in_drag:
            now = time.monotonic()
            if now >= self.wander_at:
                self.wander_at = now + self.rng.uniform(6.0, 14.0)
                self.target = wander_target(SCREEN[0], SCREEN[1], SIZE, HEIGHT, SCREEN, self.rng)
            self.cursor = approach(self.cursor, self.target, 1)
            self._move(*self.cursor)
        self._draw(self.presence.tick(TICK_MS / 1000.0))
        if self.running:
            self.root.after(TICK_MS, self._tick)

    def start(self) -> None:
        _dpi_aware()
        self._poll_thread.start()
        self.root.after(TICK_MS, self._tick)
        self.root.mainloop()


SCREEN: tuple[int, int] = (0, 0)


def _fit_screen() -> tuple[int, int]:
    root = tk.Tk()
    root.withdraw()
    root.update_idletasks()
    screen = (root.winfo_screenwidth(), root.winfo_screenheight())
    root.destroy()
    return screen


def _self_test(settings: Settings) -> None:
    """Draw 40 frames and exit; used by checks so we never ship a window this
    run and so the script is reachable from the same command the reader runs."""
    root = tk.Tk()
    root.withdraw()
    root.update_idletasks()
    companion = Companion(root, settings)
    for _ in range(40):
        frame = companion.presence.tick(0.05)
        companion._draw(frame)
    root.update()
    root.destroy()
    print("companion: drew 40 frames from", SCREEN)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Sky floating on the desktop, beside the web page.",
    )
    parser.add_argument(
        "--self-test",
        action="store_true",
        help="draw a few frames and exit (used by the checks, not the reader)",
    )
    args = parser.parse_args(argv or sys.argv[1:])
    global SCREEN
    SCREEN = _fit_screen()

    settings = Settings.from_env()
    if args.self_test:
        _self_test(settings)
        return 0

    root = tk.Tk()
    root.withdraw()
    root.update_idletasks()
    root.destroy()

    companion = Companion(tk.Tk(), settings)
    companion.start()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
