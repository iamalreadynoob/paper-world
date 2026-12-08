"""The start header: the pixel logo, the pixel title, and the version, author and release date."""

import paperworld
from paperworld import banner


def test_pixel_rows_use_known_colors():
    assert len(banner.PIXELS) % 2 == 0
    assert len({len(row) for row in banner.PIXELS}) == 1
    assert set("".join(banner.PIXELS)) <= {".", *banner.COLORS}


def test_font_has_the_title_letters():
    for word, kind, first in banner.TITLE:
        assert kind in banner.COLORS
        assert first + 5 <= len(banner.PIXELS)
        for letter in word:
            rows = banner.FONT[letter]
            assert len(rows) == 5 and all(len(row) == 5 for row in rows)


def test_title_pixels():
    rows = banner.title_pixels()
    assert len(rows) == len(banner.PIXELS)
    assert len({len(row) for row in rows}) == 1
    assert len(rows[0]) == 5 * 5 + 4
    assert rows[1].startswith("####..")
    assert set(rows[8]) <= {".", "r"}


def test_render_pixels_without_color():
    lines = banner.render_pixels(banner.PIXELS, color=False)
    assert len(lines) == len(banner.PIXELS) // 2
    assert all(len(line) <= len(banner.PIXELS[0]) for line in lines)
    assert set("".join(lines)) <= {" ", "█", "▀", "▄"}


def test_banner_sections_below_the_art():
    lines = banner.render_banner(color=False).split("\n")
    assert "\x1b" not in "\n".join(lines)
    art, sections = lines[:7], lines[7:]
    assert all(line.strip() for line in art)
    assert sections[0] == ""
    assert sections[1:] == [
        f"Version   {paperworld.__version__}",
        f"Author    {paperworld.__author__}",
        f"Released  {paperworld.__release_date__}",
    ]


def test_banner_with_color():
    text = banner.render_banner(color=True)
    assert "\x1b[38;2;157;92;230m" in text
    assert "\x1b[48;2;" in text
    assert "\x1b[38;2;224;195;255mVersion   \x1b[0m0.1.0" in text


def test_use_color_respects_no_color(monkeypatch):
    monkeypatch.setattr("sys.stdout.isatty", lambda: True)
    monkeypatch.setenv("NO_COLOR", "1")
    assert not banner.use_color()
    monkeypatch.delenv("NO_COLOR")
    assert banner.use_color()
