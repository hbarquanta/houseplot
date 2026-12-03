"""houseplot.tikz: the generated LaTeX colours equal the palette, and the committed copy is up to date."""
import re
import sys
from pathlib import Path

SRC = Path(__file__).resolve().parent.parent / "src"
sys.path.insert(0, str(SRC))
from houseplot import elements, palette, roles, tikz  # noqa: E402

DEFINE = re.compile(r"\\definecolor\{(\w+)\}\{HTML\}\{([0-9A-F]{6})\}")


def _defined(text):
    return dict(DEFINE.findall(text))


def test_camel():
    assert tikz.camel("LIGHT_BLUE") == "LightBlue"
    assert tikz.camel("INK2") == "Ink2"


def test_every_palette_colour_defined_with_its_hex():
    defined = _defined(tikz.colours_tex())
    for name, hex_value in palette.PALETTE.items():
        assert defined["hp" + tikz.camel(name)] == hex_value.lstrip("#").upper(), name


def test_fill_variant_is_mixed_with_white():
    defined = _defined(tikz.colours_tex())
    # BLUE 2a78d6 at 0.22 on white: 0.22*42+0.78*255=208.1 -> d0, 0.22*120+0.78*255=225.3 -> e1, 0.22*214+0.78*255=246.0 -> f6
    assert palette.FILL_FRACTION == 0.22
    assert defined["hpBlueFill"] == "D0E1F6"


def test_element_colours_are_the_defaults_only():
    # Pd #3f7fbf is the house Pd (decided 2026-12-03); element variants are not written to TeX, so the old
    # grey-blue Pd of the comparison (hpElPdGrey) is gone
    defined = _defined(tikz.colours_tex())
    assert defined["hpElPd"] == elements.DEFAULTS["Pd"].fill.lstrip("#").upper() == "3F7FBF"
    assert "hpElPdGrey" not in defined and "hpElHLight" not in defined


def test_only_box_fills_no_tints():
    # the house style is the "recoloured" preview (decided 2026-12-03): one light fill per colour, no lane tints
    defined = _defined(tikz.colours_tex())
    assert not [name for name in defined if name.endswith("Tint")]


def test_role_styles_fill_with_their_palette_colour():
    sty = tikz.style_sty()
    for role, name in roles.GROUPS["schematic"].items():
        assert f"hp {role}/.style={{hp box, hp fill={tikz.camel(name)}}}" in sty, role


def test_schematic_roles_as_chosen():
    # roles of the chosen schematic look (2026-12-03): step blue, method aqua, engine violet, record grey, user orange
    assert roles.GROUPS["schematic"] == {"step": "BLUE", "method": "AQUA", "engine": "VIOLET", "record": "MUTED",
                                         "user": "ORANGE"}


def test_dropped_variant_styles_absent():
    # variants B (accent bars) and D (lanes) were not chosen; their styles are not part of the house style
    sty = tikz.style_sty()
    assert "hp accent" not in sty and "hp lane" not in sty and "hp tint" not in sty


def test_no_old_tikz_hexes():
    text = tikz.colours_tex()
    assert "E08A2E" not in text and "2F6FB5" not in text


def test_committed_files_up_to_date():
    folder = tikz.DEFAULT_FOLDER
    assert (folder / tikz.COLOURS_FILE).read_text() == tikz.colours_tex()
    assert (folder / tikz.STYLE_FILE).read_text() == tikz.style_sty()


def test_write(tmp_path):
    paths = tikz.write(tmp_path)
    assert [p.name for p in paths] == [tikz.COLOURS_FILE, tikz.STYLE_FILE]
    assert _defined(paths[0].read_text()) == tikz.colour_definitions()
