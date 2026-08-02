"""URL detection helpers."""

from speech2anki.downloader.youtube import is_url


def test_is_url() -> None:
    assert is_url("https://www.youtube.com/watch?v=abc")
    assert is_url("http://example.com/a.mp3")
    assert not is_url("video.mp4")
    assert not is_url(r"C:\media\clip.wav")
