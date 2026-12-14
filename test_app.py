import tempfile
import unittest
from pathlib import Path

import app


class Tests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.folder = Path(self.tmp.name)

    def opts(self, *args):
        return app.parser().parse_args([str(self.folder), *args])

    def test_empty(self):
        with self.assertRaises(ValueError):
            app.execute(self.opts())

    def test_preview_change(self):
        self.sample()
        view, signature = app.execute(self.opts())
        self.assertIn("Preview only", view[0])
        self.assertFalse(any(p.is_dir() for p in self.folder.iterdir()))
        p = next(self.folder.iterdir())
        p.write_bytes(p.read_bytes() + b"extra")
        with self.assertRaisesRegex(ValueError, "changed"):
            app.execute(self.opts(), True, signature)


    def sample(self):
        for i in (2, 1):
            writer = app.PdfWriter()
            for _ in range(i):
                writer.add_blank_page(width=i*100, height=200)
            writer.write(str(self.folder / f"{i}.pdf"))
            writer.close()

    def test_merge_chunks(self):
        self.sample()
        app.execute(self.opts(), True)
        with next(self.folder.glob("*/merged.pdf")).open("rb") as stream:
            doc = app.PdfReader(stream)
            self.assertEqual([p.mediabox.width for p in doc.pages], [100, 200, 200])
        app.execute(self.opts("--mode", "chunks"), True)
        self.assertEqual(len(list(self.folder.glob("*/*_*.pdf"))), 3)

    def test_password(self):
        writer = app.PdfWriter()
        writer.add_blank_page(width=200, height=100)
        writer.encrypt("sample")
        writer.write(str(self.folder / "locked.pdf"))
        writer.close()
        with self.assertRaisesRegex(ValueError, "encrypted"):
            app.execute(self.opts())


if __name__ == "__main__":
    unittest.main()
