"""Local Tk/Pillow review panel. No network, file chooser, export or key entry.

The authorized host creates the ReviewSession with its trusted configuration
and supplies a separately authorized local signer. This is not an access
boundary or a production launcher. Never expose the session to a remote user.
"""
import io
import tkinter as tk
from PIL import Image, ImageOps, ImageTk

MAX_PIXELS = 40_000_000


def decode_display(raw):
    """Decode bounded image bytes in memory, honoring orientation."""
    with Image.open(io.BytesIO(raw)) as im:
        if im.width * im.height > MAX_PIXELS or getattr(im, "n_frames", 1) != 1:
            raise ValueError("unsupported display image")
        im.load()
        return ImageOps.exif_transpose(im).convert("RGB")


class ReviewPanel:
    def __init__(self, root, session_factory, sign_local):
        self.root = root
        self.sign_local = sign_local
        self.session = session_factory(self.display)
        self.tokens = self.session.pending_tokens()
        self.previous, self.total = self.session.progress()
        self.index = 0
        self.image = self.photo = None
        self.fit = True
        self.ready = self.closed = False
        self.status = tk.StringVar(master=root, value="Ready")
        tk.Label(root, textvariable=self.status).pack()
        frame = tk.Frame(root)
        frame.pack(fill="both", expand=True)
        self.canvas = tk.Canvas(frame, width=800, height=540, bg="black")
        x = tk.Scrollbar(frame, orient="horizontal", command=self.canvas.xview)
        y = tk.Scrollbar(frame, orient="vertical", command=self.canvas.yview)
        self.canvas.configure(xscrollcommand=x.set, yscrollcommand=y.set)
        y.pack(side="right", fill="y")
        x.pack(side="bottom", fill="x")
        self.canvas.pack(fill="both", expand=True)
        controls = tk.Frame(root)
        controls.pack(fill="x")
        self.buttons = []
        for decision in ("clear", "restricted", "uncertain"):
            b = tk.Button(controls, text=decision, state="disabled",
                          command=lambda d=decision: self.decide(d))
            b.pack(side="left")
            self.buttons.append(b)
        tk.Button(controls, text="Fit / 1:1", command=self.zoom).pack(side="left")
        tk.Button(controls, text="Retry view", command=self.show).pack(side="left")
        tk.Button(controls, text="Submit complete review", command=self.submit).pack(side="left")
        tk.Button(controls, text="Close session", command=self.cancel).pack(side="right")
        root.protocol("WM_DELETE_WINDOW", self.cancel)
        self.show()

    def enable(self, enabled):
        self.ready = enabled
        for button in self.buttons:
            button.configure(state="normal" if enabled else "disabled")

    def clear(self):
        self.enable(False)
        self.canvas.delete("all")
        self.image = self.photo = None

    def render(self):
        im = self.image.copy() if self.fit else self.image
        if self.fit:
            im.thumbnail((800, 540), Image.Resampling.LANCZOS)
        self.photo = ImageTk.PhotoImage(im, master=self.root)
        self.canvas.delete("all")
        self.canvas.create_image(0, 0, image=self.photo, anchor="nw")
        self.canvas.configure(scrollregion=(0, 0, im.width, im.height))
        self.canvas.xview_moveto(0)
        self.canvas.yview_moveto(0)
        self.root.update_idletasks()

    def display(self, raw):
        self.image = decode_display(raw)
        self.render()

    def zoom(self):
        if self.ready and self.image is not None:
            self.fit = not self.fit
            try:
                self.render()
            except Exception:
                self.clear()
                self.status.set("Display failed; retry view")

    def show(self):
        if self.closed:
            return
        self.clear()
        if self.index == len(self.tokens):
            self.status.set("Review complete; submit or cancel")
            return
        try:
            self.session.view(self.tokens[self.index])
        except Exception:
            self.clear()
            self.status.set("Local display unavailable; retry or cancel")
            return
        self.enable(True)
        self.status.set(f"Item {self.previous + self.index + 1} of {self.total}")

    def decide(self, decision):
        if not self.ready or self.closed:
            return
        try:
            self.session.decide(self.tokens[self.index], decision)
        except Exception:
            self.clear()
            self.status.set("Decision not accepted; retry view")
            return
        self.index += 1
        self.show()

    def submit(self):
        if self.closed or self.index != len(self.tokens):
            return
        try:
            pin, principal = self.session.signing_context()
            proof = self.sign_local(pin, principal, self.session.submission())
            self.session.commit(proof)
        except Exception:
            self.status.set("Submission not accepted; retry or cancel")
            return
        self.closed = True
        self.clear()
        self.status.set("Review recorded locally")

    def cancel(self):
        if not self.closed:
            self.session.cancel()
        self.closed = True
        self.clear()
        self.root.destroy()
