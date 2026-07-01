import tkinter as tk


class AvatarWidget(tk.Canvas):
    def __init__(self, master, size: int = 200, **kwargs):
        super().__init__(master, width=size, height=size, bg="#1e1e2e", highlightthickness=0, **kwargs)
        self.size = size
        self._mouth_open = False
        self._draw_face()

    def _draw_face(self):
        s = self.size
        cx, cy, r = s / 2, s / 2, s * 0.38
        self.delete("all")
        self.create_oval(
            cx - r, cy - r, cx + r, cy + r,
            fill="#f2c9a0", outline="#caa07a", width=3, tags="head",
        )
        eye_r = r * 0.09
        for dx in (-0.4, 0.4):
            ex, ey = cx + r * dx, cy - r * 0.15
            self.create_oval(
                ex - eye_r, ey - eye_r, ex + eye_r, ey + eye_r,
                fill="#2b2b2b", tags="eye",
            )
        self._draw_mouth(cx, cy, r)

    def _draw_mouth(self, cx, cy, r):
        self.delete("mouth")
        mouth_width = r * 0.55
        mouth_height = r * 0.35 if self._mouth_open else r * 0.08
        self.create_oval(
            cx - mouth_width / 2, cy + r * 0.35 - mouth_height / 2,
            cx + mouth_width / 2, cy + r * 0.35 + mouth_height / 2,
            fill="#7a2e2e", outline="", tags="mouth",
        )

    def toggle_mouth(self):
        self._mouth_open = not self._mouth_open
        s = self.size
        self._draw_mouth(s / 2, s / 2, s * 0.38)

    def set_mouth_closed(self):
        self._mouth_open = False
        s = self.size
        self._draw_mouth(s / 2, s / 2, s * 0.38)
