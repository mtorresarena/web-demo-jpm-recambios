import hashlib
import json
import re
import unittest
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HTML = (ROOT / "index.html").read_text(encoding="utf-8")


class SiteParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.tags = []
        self.ids = set()
        self.links = []
        self.images = []
        self.scripts = []

    def handle_starttag(self, tag, attrs):
        data = dict(attrs)
        self.tags.append((tag, data))
        if data.get("id"):
            self.ids.add(data["id"])
        if tag == "a":
            self.links.append(data)
        if tag == "img":
            self.images.append(data)
        if tag == "script":
            self.scripts.append(data)


class SiteTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.parser = SiteParser()
        cls.parser.feed(HTML)
        cls.snapshot = json.loads((ROOT / "manifest.snapshot.json").read_text(encoding="utf-8"))
        cls.sources = json.loads((ROOT / "image-sources.json").read_text(encoding="utf-8"))

    def test_required_files_exist(self):
        for name in ("index.html", "styles.css", "script.js", "image-sources.json", "manifest.snapshot.json", "README.md"):
            self.assertTrue((ROOT / name).is_file(), name)

    def test_build_marker_and_language(self):
        self.assertIn("JPM-RECAMBIOS-DEMO-20260726", HTML)
        self.assertRegex(HTML, r'<html\s+lang="es"')

    def test_manifest_contact_facts_are_rendered(self):
        contact = self.snapshot["contact"]
        for value in (contact["phone"], contact["email"], "Polígono Industrial El Portal", "avenida Cantos Ropero, C 13, Nave 6", "09:00–14:00 y 16:00–19:00"):
            self.assertIn(value, HTML)
        hrefs = {link.get("href") for link in self.parser.links}
        self.assertIn("tel:+34671900289", hrefs)
        self.assertIn("mailto:tienda@jpmrecambios.com", hrefs)
        self.assertIn(contact["whatsapp"], hrefs)

    def test_authorized_services_and_catalog_are_rendered(self):
        for service in self.snapshot["company"]["services"]:
            self.assertIn(service, HTML)
        for family in self.snapshot["company"]["catalog_families"]:
            self.assertIn(family, HTML)

    def test_no_forbidden_editorial_content(self):
        visible = re.sub(r"<!--.*?-->|<script.*?</script>|<style.*?</style>|<[^>]+>", " ", HTML, flags=re.S | re.I).lower()
        for forbidden in ("€", "precio", "en stock", "disponible", "testimonio", "nuestros clientes", "inteligencia artificial"):
            self.assertNotIn(forbidden, visible)
        self.assertNotRegex(HTML.lower(), r"<video\b|youtube|vimeo")

    def test_semantics_and_skip_link(self):
        names = [tag for tag, _ in self.parser.tags]
        for required in ("header", "nav", "main", "section", "footer", "h1"):
            self.assertIn(required, names)
        self.assertIn("contenido", self.parser.ids)
        self.assertTrue(any(link.get("href") == "#contenido" for link in self.parser.links))

    def test_mobile_menu_works_without_javascript(self):
        details = [attrs for tag, attrs in self.parser.tags if tag == "details"]
        summaries = [attrs for tag, attrs in self.parser.tags if tag == "summary"]
        self.assertTrue(details)
        self.assertTrue(any(item.get("aria-label") for item in summaries))
        self.assertIn("Escape", (ROOT / "script.js").read_text(encoding="utf-8"))

    def test_images_are_approved_local_assets_with_dimensions(self):
        approved = {item["file"]: item for item in self.sources["assets"]}
        for image in self.parser.images:
            src = image.get("src")
            self.assertIn(src, approved)
            self.assertTrue(image.get("alt") is not None)
            self.assertLessEqual(int(image["width"]), int(approved[src]["dimensions"].split("x")[0]))
            self.assertLessEqual(int(image["height"]), int(approved[src]["dimensions"].split("x")[1]))

    def test_asset_integrity(self):
        for item in self.sources["assets"]:
            path = ROOT / item["file"]
            self.assertTrue(path.is_file(), item["file"])
            digest = hashlib.sha256(path.read_bytes()).hexdigest()
            self.assertEqual(item["sha256"], digest, item["file"])

    def test_local_references_exist_and_no_remote_embeds(self):
        refs = re.findall(r'(?:src|href)="([^"]+)"', HTML)
        for ref in refs:
            if ref.startswith(("assets/", "styles.css", "script.js")):
                self.assertTrue((ROOT / ref).is_file(), ref)
        self.assertNotRegex(HTML, r'<(?:img|script|link)[^>]+(?:src|href)="https?://')


if __name__ == "__main__":
    unittest.main()
