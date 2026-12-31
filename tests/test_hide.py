import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "dejavu"))
from hide import hide  # noqa: E402

FAKE = "abc123"


class Hide(unittest.TestCase):
    def test_password_is_gone(self):
        for text in (
            f'"password": "{FAKE}"',
            f"'senha': '{FAKE}'",
            f"DB_PASSWORD={FAKE}",
            f"minha senha e {FAKE}",
            f"a senha é {FAKE}",
            f"my password is {FAKE}",
            f"senha: abc {FAKE} xyz",
            f"Authorization: Bearer {FAKE}",
            f'"Authorization": "Basic {FAKE}"',
            f"curl -H 'Bearer {FAKE}xx'",
            f"postgres://user:{FAKE}@host/db",
            f"https://user:p@{FAKE}@host",
            f'client_secret = "{FAKE}"',
            f"api-key: {FAKE}",
        ):
            with self.subTest(text=text):
                self.assertNotIn(FAKE, hide(text))

    def test_normal_text_stays(self):
        for text in (
            "conserte o filtro de senhas",
            "the basic understanding of a bearer of news",
            "veja https://github.com/gazzire/De-Javu",
            "conte os tokens e depois pare",
        ):
            with self.subTest(text=text):
                self.assertEqual(hide(text), text)


if __name__ == "__main__":
    unittest.main()
