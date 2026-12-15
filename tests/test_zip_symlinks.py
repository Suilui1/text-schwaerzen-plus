"""Das ZIP muß Symlinks erhalten (15.12.2026).

Anlaß: Die macOS-ZIPs der 2.10.99 verloren beim Packen die Symlinks des App-Bündels
(`python3.12 -> python3__dot__12`, `Python -> …`). Die App brach beim Start mit
»No module named '_struct'« ab. `zipfile.write()` folgt Symlinks; dieser Test hält fest,
daß sie im ZIP als Symlinks stehen bleiben.
"""
from __future__ import annotations

import importlib.util
import stat
import zipfile
from pathlib import Path

import pytest

WURZEL = Path(__file__).resolve().parents[1]


def lade_packer():
    pfad = WURZEL / "tools" / "zip_utf8.py"
    spec = importlib.util.spec_from_file_location("zip_utf8", pfad)
    modul = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modul)
    return modul


def test_zip_bewahrt_symlinks(tmp_path):
    quelle = tmp_path / "paket"
    (quelle / "app" / "ordner").mkdir(parents=True)
    (quelle / "app" / "inhalt.txt").write_text("Inhalt", encoding="utf-8")
    (quelle / "app" / "ordner" / "datei.txt").write_text("drinnen", encoding="utf-8")
    try:
        (quelle / "app" / "dateilink").symlink_to("inhalt.txt")
        (quelle / "app" / "ordnerlink").symlink_to("ordner", target_is_directory=True)
    except (OSError, NotImplementedError) as fehler:
        pytest.skip("Symlinks sind hier nicht verfügbar: %s" % fehler)

    ziel = tmp_path / "paket.zip"
    assert lade_packer().packen(quelle, ziel) == 0

    with zipfile.ZipFile(ziel) as z:
        for name, soll in (("app/dateilink", "inhalt.txt"), ("app/ordnerlink", "ordner")):
            info = z.getinfo(name)
            modus = (info.external_attr >> 16) & 0o170000
            assert modus == stat.S_IFLNK, "%s steht nicht als Symlink im ZIP" % name
            assert z.read(info).decode("utf-8") == soll
        assert z.read("app/inhalt.txt") == b"Inhalt"
