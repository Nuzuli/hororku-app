"""Uji asap headless UI HororKu. Jalankan: xvfb-run -a python tests/smoke_ui.py

WAJIB lulus sebelum rilis. Menguji: generator semua kombinasi
tema x tokoh x akhir, tab Buat Film (buat + salin), tab Contoh,
checklist + persistensi, screenshot headless.
"""
import json
import os
import random
import sys
import tempfile
import traceback

sys.path.insert(0, os.getcwd())
_tmpdir = tempfile.mkdtemp(prefix="hororku-smoke-")
_data_path = os.path.join(_tmpdir, "hororku.json")
os.environ["HORORKU_DATA_PATH"] = _data_path

from kivy.config import Config
Config.set("graphics", "headless", "1")
Config.set("graphics", "width", "420")
Config.set("graphics", "height", "800")

try:
    import main as m

    # Generator murni: semua kombinasi menghasilkan naskah utuh
    rng = random.Random(42)
    judul_set = set()
    for tema in m.TEMA:
        for tokoh in m.TOKOH:
            for akhir in m.AKHIR:
                naskah = m.buat_film(tema, tokoh, akhir, rng=rng)
                assert "LOGLINE:" in naskah
                for i in range(1, 5):
                    assert "ADEGAN %d" % i in naskah, naskah
                assert naskah.count("Prompt video:") == 4, naskah
                assert "{nama}" not in naskah and "{peran}" not in naskah
                judul_set.add(naskah.splitlines()[0])
    print("GENERATOR OK: %d kombinasi, %d judul berbeda"
          % (len(m.TEMA) * len(m.TOKOH) * len(m.AKHIR), len(judul_set)))

    app = m.HororKuApp()
    root = app.build()
    print("BUILD OK")

    from kivy.base import EventLoop
    from kivy.core.window import Window
    Window.add_widget(root)
    for _ in range(10):
        EventLoop.idle()

    # Salin sebelum buat: menolak dengan pesan, bukan crash
    assert app._on_salin() is False
    assert "Buat filmnya dulu" in app.hasil_status.text
    print("SALIN-KOSONG OK:", app.hasil_status.text)

    # Buat film lewat UI untuk tiap tema
    for tema in m.TEMA:
        app.tema_spinner.text = tema
        assert app._on_buat() is True
        assert "ADEGAN 4" in app.hasil_text.text
        assert app.hasil_text.text.count("Prompt video:") == 4
    print("BUAT OK:", app.hasil_status.text)
    print("JUDUL TERAKHIR:", app.hasil_text.text.splitlines()[0])

    copied = app._on_salin()
    assert app.hasil_status.text, "status salin kosong"
    print("SALIN OK: berhasil=%s status=%r" % (copied, app.hasil_status.text))

    # Tab Film: widget video terbuat, file film ada, tombol tidak crash
    assert os.path.isfile("film-contoh.mp4"), "film-contoh.mp4 hilang"
    app._show_tab("film")
    for _ in range(10):
        EventLoop.idle()
    assert app.video is not None
    assert app.video.source.endswith("film-contoh.mp4")
    app._on_putar()  # headless boleh gagal putar, tidak boleh crash
    app._on_ulang()
    app._show_tab("buat")  # pindah tab menjeda video
    print("FILM OK: tab Film + widget Video + film-contoh.mp4 ada")

    # Tab Contoh
    app._show_tab("contoh")
    for _ in range(10):
        EventLoop.idle()
    assert "SUMUR TERAKHIR" in m.CONTOH_TEKS
    print("CONTOH OK")

    # Checklist: centang -> tersimpan -> muat ulang
    app._show_tab("checklist")
    app.checkboxes[0].active = True
    app.checkboxes[3].active = True
    with open(_data_path, encoding="utf-8") as fh:
        stored = json.load(fh)
    assert stored["checklist"][0] is True and stored["checklist"][3] is True
    assert stored["checklist"][1] is False
    app.data["checklist"] = [False] * len(m.CHECKLIST_ITEMS)
    app._load_data()
    assert app.data["checklist"][0] is True
    print("CHECKLIST OK: centang tersimpan dan termuat ulang")

    # Screenshot: tab Film (fitur baru v0.1.1), poster tampil lagi
    app._show_tab("film")
    app.poster.opacity = 1
    app.video.opacity = 0
    app.btn_putar.text = "PUTAR"
    app.film_status.text = "Tekan PUTAR untuk menonton."
    for _ in range(10):
        EventLoop.idle()
    shot = Window.screenshot(name="screenshot-headless.png")
    if shot and os.path.basename(shot) != "screenshot-headless.png":
        os.replace(shot, "screenshot-headless.png")
    assert os.path.isfile("screenshot-headless.png")
    print("SCREENSHOT OK")
except Exception:
    traceback.print_exc()
    print("SMOKE FAIL")
    sys.exit(1)
print("SMOKE OK")
