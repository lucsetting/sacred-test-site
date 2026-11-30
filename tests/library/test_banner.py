"""O topo da página inicial: imagem do momento, vídeo curto e saudação (parte do ticket 2)."""
from support import BrowserCase

MOMENTS = ("welcome", "morning", "afternoon", "evening")


class Banner(BrowserCase):
    def test_every_picture_and_video_of_the_top_responds(self):
        # A varredura parada não vê endereços montados em script: confere aqui.
        page = self.named_page("Maria")
        for moment in MOMENTS:
            for address, kind in (
                (f"/app/assets/art/jesus-{moment}.webp", "image/webp"),
                (f"/app/assets/video/jesus-{moment}.mp4", "video/mp4"),
            ):
                with self.subTest(address):
                    response = page.request.get(address)
                    self.assertEqual(response.status, 200)
                    self.assertEqual(response.headers["content-type"], kind)
