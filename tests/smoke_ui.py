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

    # Tab Film: slideshow gambar (BUKAN pemutar video — ffpyplayer
    # crash native di HP kelas bawah pada v0.1.1)
    for nama_file, _sub in m.FILM_ADEGAN:
        assert os.path.isfile(nama_file), nama_file + " hilang"
    assert os.path.isfile("ambient.ogg"), "ambient.ogg hilang"
    assert not hasattr(app, "video"), "widget Video harus sudah dihapus"
    app._show_tab("film")
    for _ in range(10):
        EventLoop.idle()
    assert len(app.film_images) == 4
    assert app.film_idx == 0
    assert app.film_images[0].opacity == 1
    assert app.film_images[1].opacity == 0
    assert app.film_subtitle.text == m.FILM_ADEGAN[0][1]
    # Tidak ada gambar/widget transparan yang menutupi tombol PUTAR
    def _rect_window(w):
        # pos widget Kivy di pohon layout ini sudah koordinat jendela
        return (w.x, w.y, w.x + w.width, w.y + w.height)
    bx0, by0, bx1, by1 = _rect_window(app.btn_putar)
    bcx, bcy = (bx0 + bx1) / 2, (by0 + by1) / 2
    for img in app.film_images:
        assert img.disabled, "gambar adegan harus disabled (anti overlay)"
        ix0, iy0, ix1, iy1 = _rect_window(img)
        assert not (ix0 <= bcx <= ix1 and iy0 <= bcy <= iy1), \
            "gambar adegan menutupi tombol PUTAR"
    print("OVERLAY OK: tombol PUTAR tidak tertutup gambar")
    # Putar -> jeda -> lanjut lewat dispatch on_press (simulasi sentuhan
    # tombol, bukan memanggil handler langsung)
    app.btn_putar.dispatch("on_press")
    assert app.film_playing is True and app.btn_putar.text == "JEDA", \
        (app.film_playing, app.btn_putar.text)
    assert "Memutar" in app.film_status.text, app.film_status.text
    # Indikator detik berubah saat tick berjalan
    status_awal = app.film_status.text
    app._film_tick(1.0)
    assert app.film_status.text != status_awal, app.film_status.text
    assert "detik 1/" in app.film_status.text, app.film_status.text
    app.film_elapsed = 0.0
    app.btn_putar.dispatch("on_press")  # jeda
    assert app.film_playing is False and app.btn_putar.text == "PUTAR"
    assert "Jeda" in app.film_status.text
    app.btn_putar.dispatch("on_press")  # lanjut lagi
    assert app.film_playing is True
    # Tick melewati batas adegan: maju 1/4 -> 2/4 -> ... -> selesai
    for target in (1, 2, 3):
        app._film_tick(m.FILM_DURASI_PER_ADEGAN)
        assert app.film_idx == target, (app.film_idx, target)
        assert app.film_images[target].opacity == 1
        assert app.film_subtitle.text == m.FILM_ADEGAN[target][1]
    app._film_tick(m.FILM_DURASI_PER_ADEGAN)  # adegan terakhir habis
    assert app.film_playing is False
    assert "Selesai" in app.film_status.text
    assert app.film_progress.value == app.film_progress.max
    # PUTAR setelah selesai = ulang dari awal
    assert app._on_putar() is True
    assert app.film_idx == 0 and app.film_playing is True
    # ULANG eksplisit + pindah tab menjeda
    app._film_tick(m.FILM_DURASI_PER_ADEGAN)
    assert app.film_idx == 1
    assert app._on_ulang() is True
    assert app.film_idx == 0 and app.film_elapsed == 0
    app._show_tab("buat")
    assert app.film_playing is False, "pindah tab harus menjeda film"
    print("FILM OK: slideshow 4 adegan, putar/jeda/ulang/selesai jalan")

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

    # Screenshot: tab Film menampilkan adegan 1 + subtitle
    app._show_tab("film")
    app.film_elapsed = 0.0
    app._film_tampil(0)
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
