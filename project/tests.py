from django.conf import settings
from django.test import TestCase, override_settings
from django_vite.core.asset_loader import DjangoViteAssetLoader

MANIFEST = settings.BASE_DIR / "static" / "manifest.json"  # written by `npm run build`


def _reset_vite_loader():
    # django-vite caches its config in a singleton and ignores override_settings.
    DjangoViteAssetLoader._instance = None


@override_settings(
    DJANGO_VITE={"default": {**settings.DJANGO_VITE["default"], "dev_mode": False}}
)
class ProductionAssetsTests(TestCase):
    """Pages render from the built manifest with dev_mode=False (bug-1)."""

    @classmethod
    def setUpClass(cls):
        # Check before super(): if setUpClass raises, tearDownClass never runs.
        if not MANIFEST.exists():
            raise FileNotFoundError(f"{MANIFEST} is missing; run `npm run build` first.")
        super().setUpClass()

    def setUp(self):
        _reset_vite_loader()
        self.addCleanup(_reset_vite_loader)

    def test_index_links_built_css(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'href="/static/css/style.css"')

    def test_hello_vite_links_built_css_and_js(self):
        response = self.client.get("/hello-vite/")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'href="/static/css/style.css"')
        self.assertContains(response, 'src="/static/js/hello-bundle.js"')
