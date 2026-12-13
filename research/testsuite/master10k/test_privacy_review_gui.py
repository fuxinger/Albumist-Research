"""Synthetic images and session fixture; real local Tk widgets."""
import io
import tkinter as tk
import unittest
from PIL import Image
from privacy_review_gui import ReviewPanel, decode_display


def picture():
    out = io.BytesIO()
    Image.new("RGB", (1000, 600), "blue").save(out, format="PNG")
    return out.getvalue()


class FixtureSession:
    def __init__(self, display):
        self.display = display
        self.raw = picture()
        self.answers = []
        self.commits = []
        self.cancelled = False

    def tokens(self):
        return ("a", "b")

    def pending_tokens(self):
        return self.tokens()

    def progress(self):
        return 0, len(self.tokens())

    def view(self, token):
        self.display(self.raw)

    def decide(self, token, decision):
        self.answers.append((token, decision))

    def signing_context(self):
        return "fixture-pin", "fixture-principal"

    def submission(self):
        return b"fixture-submission"

    def commit(self, proof):
        self.commits.append(proof)

    def cancel(self):
        self.cancelled = True


class GuiTests(unittest.TestCase):
    def setUp(self):
        self.root = tk.Tk()
        self.addCleanup(self.cleanup)
        self.signs = []
        self.panel = ReviewPanel(self.root, FixtureSession, self.sign)
        self.session = self.panel.session

    def cleanup(self):
        try:
            self.root.destroy()
        except tk.TclError:
            pass

    def sign(self, *args):
        self.signs.append(args)
        return "fixture-proof"

    def test_explicit_decisions_and_submit(self):
        p = self.panel
        p.submit()
        self.assertEqual(self.signs, [])
        p.buttons[0].invoke()
        p.buttons[2].invoke()
        self.assertEqual(self.session.answers, [("a", "clear"), ("b", "uncertain")])
        self.assertIsNone(p.photo)
        p.submit()
        self.assertEqual(self.session.commits, ["fixture-proof"])
        self.assertTrue(p.closed)

    def test_resumed_progress_only_pending(self):
        class ResumedSession(FixtureSession):
            def pending_tokens(self):
                return ("b",)

            def progress(self):
                return 1, 2

        panel = ReviewPanel(self.root, ResumedSession, self.sign)
        self.assertEqual(panel.status.get(), "Item 2 of 2")
        panel.submit()
        self.assertEqual(self.signs, [])
        panel.buttons[2].invoke()
        self.assertEqual(panel.session.answers, [("b", "uncertain")])
        panel.submit()
        self.assertEqual(panel.session.commits, ["fixture-proof"])

    def test_zoom_full_resolution(self):
        p = self.panel
        self.assertEqual(p.photo.width(), 800)
        p.zoom()
        self.assertEqual(p.photo.width(), 1000)
        self.assertEqual(p.photo.height(), 600)

    def test_bad_image_disables_decisions(self):
        p = self.panel
        self.session.raw = b"bad"
        p.show()
        self.assertFalse(p.ready)
        self.assertIsNone(p.photo)
        p.decide("clear")
        self.assertEqual(self.session.answers, [])
        self.session.raw = picture()
        p.show()
        self.assertTrue(p.ready)

    def test_cancel_does_not_submit(self):
        p = self.panel
        p.decide("restricted")
        p.cancel()
        self.assertTrue(self.session.cancelled)
        self.assertEqual(self.session.commits, [])

    def test_signing_failure_does_not_close(self):
        p = self.panel
        p.decide("clear")
        p.decide("restricted")
        def fail(*args):
            raise ValueError("fixture failure")
        p.sign_local = fail
        p.submit()
        self.assertFalse(p.closed)
        self.assertEqual(self.session.commits, [])
        p.sign_local = self.sign
        p.submit()
        self.assertTrue(p.closed)


class DecodeTests(unittest.TestCase):
    def test_memory_decode(self):
        self.assertEqual(decode_display(picture()).size, (1000, 600))

    def test_multiframe_rejected(self):
        out = io.BytesIO()
        Image.new("RGB", (20, 20), "red").save(out, format="GIF", save_all=True,
            append_images=[Image.new("RGB", (20, 20), "green")])
        with self.assertRaises(ValueError):
            decode_display(out.getvalue())


if __name__ == "__main__":
    unittest.main()
