"""HororKu — aplikasi Android (Kivy) v0.1.2.

Generator film horor pendek: pilih tema, tokoh, dan akhir cerita,
lalu aplikasi menyusun judul, logline, dan naskah 4 adegan lengkap
dengan narasi dan prompt video bahasa Inggris siap salin ke
Kling/Dreamina. 100% lokal/offline: tanpa izin INTERNET, tanpa akun.
Konten original hasil template variasi acak di dalam aplikasi.

Pelajaran Kivy yang dipatuhi:
- background_down StringProperty: isi "" saja, bukan tuple warna.
- Tombol background_normal="".
- State tidak di self.x/self.y/self.center.
- Tanpa emoji/glyph eksotis (kotak kosong di font HP kelas bawah).
"""

import json
import os
import random

from kivy.app import App
from kivy.core.clipboard import Clipboard
from kivy.core.window import Window
from kivy.graphics import Color, Rectangle
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.checkbox import CheckBox
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.image import Image as KivyImage
from kivy.uix.label import Label
from kivy.uix.scrollview import ScrollView
from kivy.uix.spinner import Spinner
from kivy.uix.textinput import TextInput
from kivy.clock import Clock
from kivy.uix.progressbar import ProgressBar

BG = (0.05, 0.05, 0.08, 1)
PANEL = (0.13, 0.13, 0.17, 1)
RED = (0.72, 0.10, 0.12, 1)
RED_DARK = (0.45, 0.07, 0.09, 1)
WHITE = (1, 1, 1, 1)
DIM = (0.72, 0.72, 0.78, 1)

# ---------------------------------------------------------------- data
# Setiap tema: judul-judul, logline, dan 3 adegan pertama (pembuka,
# teror naik, puncak) dalam beberapa variasi. Adegan ke-4 ditentukan
# oleh pilihan akhir. {nama} dan {peran} diisi dari tokoh pilihan.
# Prompt video bahasa Inggris mengikuti adegannya.

TOKOH = {
    "Pemuda pulang kampung": ("Raka", "pemuda yang baru pulang kampung"),
    "Mahasiswi kos": ("Sinta", "mahasiswi yang baru pindah kos"),
    "Satpam malam": ("Pak Darto", "satpam yang jaga malam sendirian"),
    "Ibu muda": ("Ratna", "ibu muda yang baru pindah rumah"),
    "Konten kreator": ("Dimas", "konten kreator yang berburu tempat angker"),
}

TEMA = {
    "Sumur tua": {
        "judul": ["SUMUR TERAKHIR", "JANGAN JAWAB SUMUR ITU", "BISIKAN DARI DASAR SUMUR"],
        "logline": [
            "{nama}, {peran}, mendengar namanya dipanggil dari sumur tua dengan suara orang yang sudah lama meninggal.",
            "Sumur tua di belakang rumah tidak pernah kering, dan malam ini {nama} tahu alasannya: ada yang tinggal di dasarnya.",
        ],
        "adegan": [
            [("Malam, hujan gerimis. {nama} menyorotkan senter ke sumur tua di halaman belakang. Dari dasar sumur terdengar bisikan memanggil namanya.",
              "rainy night, old stone well in a backyard, flashlight beam, whispering voice from the well, cinematic Indonesian horror"),
             ("{nama} menimba air untuk wudu tengah malam. Ember naik sendiri, penuh, padahal tali tidak ditarik siapa-siapa.",
              "old well at midnight, bucket rising by itself full of dark water, no one pulling the rope, slow zoom, horror")],
            [("Bisikan itu kini jelas: suara orang terdekat yang sudah meninggal, meminta tolong. Air sumur beriak sendiri.",
              "well water rippling by itself at night, familiar dead voice whispering for help, camera push-in, dread"),
             ("{nama} menyorot ke dalam sumur. Di permukaan air ada pantulan wajah perempuan — padahal {nama} sendirian.",
              "flashlight into deep well, woman's face reflected in black water, protagonist alone, horror close-up")],
            [("Sosok berambut panjang merangkak keluar dari bibir sumur, gerakannya patah-patah, kepalanya menoleh 180 derajat ke arah {nama}.",
              "long-haired ghost woman crawling out of old well, jerky movements, head turning unnaturally, jumpscare horror"),
             ("Tangan pucat muncul dari dalam sumur dan mencengkeram pergelangan {nama}, menariknya perlahan ke bibir sumur.",
              "pale hand grabbing wrist from inside dark well, pulling victim toward the edge, terrifying close-up")],
        ],
    },
    "Rumah tua": {
        "judul": ["KAMAR YANG DIKUNCI", "RUMAH WARISAN", "JANGAN BUKA PINTU BELAKANG"],
        "logline": [
            "{nama}, {peran}, menempati rumah warisan yang satu kamarnya selalu terkunci — dan malam ini kunci itu berputar sendiri.",
            "Setiap tengah malam ada langkah kaki di lantai atas rumah tua itu, padahal {nama} tinggal sendirian.",
        ],
        "adegan": [
            [("Malam pertama. {nama} mendengar kursi bergeser di ruang makan, padahal semua pintu terkunci dari dalam.",
              "old Indonesian house at night, chair scraping by itself in empty dining room, locked doors, cinematic horror"),
             ("{nama} menemukan foto keluarga lama. Di foto itu ada satu sosok berdiri di belakang, wajahnya dicoret hitam.",
              "old family photograph, extra figure standing behind with scratched-out face, flashlight, horror discovery")],
            [("Langkah kaki menuruni tangga satu-satu, berhenti tepat di depan pintu kamar {nama}. Gagang pintu bergerak perlahan.",
              "slow footsteps descending stairs, stopping at bedroom door, door handle turning by itself, horror tension"),
             ("Dari kamar terkunci terdengar suara anak kecil berhitung: satu... dua... tiga... dan berhenti di angka yang sama setiap malam.",
              "child counting voice behind locked door at midnight, dark hallway, old house, chilling horror")],
            [("Pintu kamar terkunci terbuka sendiri. Di dalamnya, sosok perempuan duduk membelakangi, menyisir rambut yang tidak habis-habis.",
              "locked room door opening by itself, woman sitting with back turned combing endless hair, jumpscare horror"),
             ("{nama} berbalik dan seluruh foto di dinding kini menatap ke arahnya, termasuk sosok berwajah coret yang kini tersenyum.",
              "wall portraits all staring at camera, scratched-face figure now smiling, terrifying reveal, horror")],
        ],
    },
    "Kosan": {
        "judul": ["KAMAR SEBELAH", "KOSAN LANTAI TIGA", "TETANGGA YANG TIDAK ADA"],
        "logline": [
            "{nama}, {peran}, baru tahu kamar sebelah kosannya sudah kosong bertahun-tahun — padahal tiap malam ada yang mandi jam 2 pagi.",
            "Ibu kos cuma berpesan satu: jangan pernah ketuk kamar nomor 13. Malam ini dari kamar itu terdengar tangisan.",
        ],
        "adegan": [
            [("Jam 2 pagi, suara shower dari kamar sebelah. {nama} mengetuk dinding. Suara air berhenti — lalu ada ketukan balasan, tiga kali.",
              "boarding house at 2am, shower sound from empty next room, knock on wall answered by three knocks, horror"),
             ("{nama} pulang larut dan melihat perempuan berambut panjang berdiri di ujung lorong lantai tiga, menghadap dinding.",
              "dark boarding house corridor, long-haired woman facing the wall at far end, flickering light, horror")],
            [("Ibu kos bilang kamar sebelah kosong sejak penghuninya meninggal tiga tahun lalu. Malam itu juga, suara shower terdengar lagi.",
              "landlady revealing empty room secret, shower sound starting again at night, dread, Indonesian horror"),
             ("Di bawah pintu kamar 13, selembar kertas meluncur keluar: tulisan tangan basah, 'jangan tidur malam ini'.",
              "wet handwritten note sliding under door number 13, 'do not sleep tonight', horror close-up")],
            [("{nama} membuka pintu kamar sebelah yang tidak terkunci. Lantai basah, shower menyala, dan sosok itu menoleh dari balik tirai kamar mandi.",
              "empty room door opening, wet floor, shower running, ghost turning behind bathroom curtain, jumpscare"),
             ("Ketukan dari dinding kini dari dalam kamar {nama} sendiri. Perlahan, sosok basah merangkak keluar dari lemari pakaian.",
              "wet ghost crawling out of wardrobe in small boarding room, jerky movement, terrifying horror")],
        ],
    },
    "Hutan": {
        "judul": ["JALAN PULANG", "HUTAN LARANGAN", "SUARA DARI RIMBA"],
        "logline": [
            "{nama}, {peran}, tersesat di hutan larangan dan mengikuti suara gamelan yang ternyata tidak pernah ada.",
            "Di hutan itu, kalau ada yang memanggil namamu dari belakang, jangan menoleh. {nama} baru ingat pesan itu setelah menoleh.",
        ],
        "adegan": [
            [("Senja di tepi hutan. {nama} mendengar gamelan sayup dari dalam rimba, padahal desa terdekat berjam-jam jauhnya.",
              "dusk at forest edge, distant gamelan music from deep jungle, mist, Indonesian folk horror"),
             ("Jalan setapak yang sama dilewati {nama} tiga kali. Pohon beringin besar itu selalu kembali di depan.",
              "lost in dark forest, same banyan tree appearing again and again, loop path, folk horror")],
            [("Suara ibu {nama} memanggil dari balik pohon, persis suaranya. Tapi ibu sedang di rumah, jauh dari hutan ini.",
              "mother's voice calling from behind trees in dark forest, mimic ghost, chilling folk horror"),
             ("Jejak kaki basah muncul di tanah, mengikuti {nama} langkah demi langkah, tanpa ada orangnya.",
              "wet footprints appearing in forest soil following protagonist step by step, invisible follower, horror")],
            [("{nama} menoleh. Sosok tinggi kurus berdiri di antara pohon, wajahnya kosong, dan suara gamelan berhenti seketika.",
              "tall thin faceless figure standing between trees, gamelan music stopping suddenly, jumpscare folk horror"),
             ("Semua pohon kini berwajah. Ratusan mata terbuka di batang-batangnya, menatap {nama} yang berlari tanpa arah.",
              "trees with faces and opening eyes in dark forest, protagonist running in panic, surreal horror")],
        ],
    },
    "Jembatan": {
        "judul": ["JEMBATAN TENGAH MALAM", "PENUMPANG TERAKHIR", "JANGAN BERHENTI DI JEMBATAN"],
        "logline": [
            "{nama}, {peran}, selalu melewati jembatan tua itu tengah malam, sampai suatu malam ada perempuan berdiri di tengahnya.",
            "Warga bilang jangan pernah berhenti di jembatan itu setelah jam 12. Motor {nama} mati tepat di tengahnya.",
        ],
        "adegan": [
            [("Tengah malam, kabut tebal di atas sungai. {nama} melintasi jembatan tua dan melihat perempuan berbaju putih berdiri di pagar jembatan.",
              "foggy old bridge at midnight over river, woman in white standing on railing, cinematic horror"),
             ("Motor {nama} mati tepat di tengah jembatan. Sunyi total, bahkan suara sungai hilang.",
              "motorcycle dying in middle of foggy bridge at midnight, total silence, dread, horror")],
            [("Perempuan itu kini di belakang {nama}, jaraknya separuh. Setiap {nama} menoleh, ia lebih dekat, tapi tidak pernah terlihat bergerak.",
              "woman in white getting closer each time protagonist looks back, never seen moving, bridge horror"),
             ("Dari bawah jembatan terdengar suara orang minta tolong, persis suara {nama} sendiri.",
              "voice identical to protagonist calling for help from under bridge, fog, chilling horror")],
            [("{nama} menoleh terakhir kali: wajah perempuan itu tepat di depan wajahnya, mata hitam legam, mulut terbuka tanpa suara.",
              "ghost woman face inches from camera, pitch black eyes, silent scream, bridge jumpscare horror"),
             ("Tangan-tangan pucat muncul dari pagar jembatan, menarik {nama} ke arah sungai yang gelap di bawah.",
              "pale hands reaching from bridge railing pulling victim toward dark river below, terrifying horror")],
        ],
    },
}

AKHIR = {
    "Jumpscare": [
        ("Layar gelap mendadak. Satu detik sunyi, lalu wajah sosok itu memenuhi layar dengan jeritan. Teks muncul: 'Dia masih di sana.'",
         "sudden black screen, one second silence, ghost face filling screen with scream, horror ending title card"),
        ("Kamera jatuh ke tanah, gambar miring. Langkah kaki mendekat, lalu sosok itu membungkuk menatap kamera. Gelap.",
         "camera falling to ground, footsteps approaching, ghost bending down staring into lens, cut to black"),
    ],
    "Twist": [
        ("Pagi hari, warga menemukan {nama} duduk diam menatap kosong. Sejak malam itu, {nama} tidak pernah bicara lagi — tapi tiap tengah malam, mulutnya bergerak mengikuti bisikan yang tidak terdengar.",
         "morning after, protagonist sitting silent with empty stare, lips moving to unheard whisper at midnight, twist ending"),
        ("Ternyata sosok itu bukan mengejar {nama}. Ia memperingatkan: yang sebenarnya berbahaya sudah ikut pulang dan kini berdiri di belakang penonton.",
         "ghost was warning protagonist, real danger followed home, figure standing behind viewer, twist horror ending"),
    ],
    "Selamat": [
        ("{nama} berlari tanpa menoleh sampai azan subuh terdengar. Suara di belakang berhenti. Tapi di cermin rumah, bayangannya tersenyum sendiri.",
         "protagonist escaping until dawn call to prayer, horror stopping, mirror reflection smiling on its own, ending"),
        ("{nama} selamat sampai rumah dan mengunci semua pintu. Lega. Lalu dari dalam rumah, terdengar ketukan tiga kali dari kamar sebelah.",
         "protagonist safe at home locking doors, relief, then three knocks from inside next room, horror ending"),
    ],
}

CONTOH_TEKS = """SUMUR TERAKHIR (durasi sekitar 1 menit)

LOGLINE: Pemuda pulang ke rumah warisan neneknya di Bogor, dan sumur tua di halaman belakang memanggil namanya dengan suara neneknya yang sudah meninggal.

ADEGAN 1 - PEMBUKA (0:00-0:10)
Malam, hujan gerimis. RAKA (25) tiba di rumah tua, menyorotkan senter.
Narasi: "Nenek selalu bilang, jangan pernah jawab kalau sumur itu memanggil."
Prompt video: rainy night, old Indonesian house, young man with flashlight, cinematic horror

ADEGAN 2 - TEROR NAIK (0:10-0:30)
Dari arah sumur terdengar bisikan: "Raka... tolong Nenek..."
Raka mendekat. Air sumur beriak sendiri padahal tidak ada yang menyentuh.
Prompt video: old stone well at night, water rippling by itself, whispering voice, slow camera push-in

ADEGAN 3 - JUMPSCARE (0:30-0:45)
Raka menyorot ke dalam sumur. Wajah perempuan berambut panjang menatap balik dari permukaan air - lalu sosok itu sudah berdiri di belakangnya.
Prompt video: long-haired woman face reflected in well water, sudden appearance behind man, jumpscare

ADEGAN 4 - PENUTUP (0:45-1:00)
Layar gelap. Suara Raka dari dalam sumur: "Tolong... ini Raka..."
Teks: "Kalau sumur memanggil namamu, jangan dijawab."
Prompt video: black screen, echoing voice from deep well, horror ending title card"""

CHECKLIST_ITEMS = [
    "Buat naskah di tab Buat Film, salin seluruhnya ke catatan.",
    "Tempel prompt video tiap adegan ke Kling/Dreamina, buat klip 5-10 detik per adegan (4 klip).",
    "Jaga tokoh dan pakaian konsisten: pakai foto/gambar tokoh yang sama sebagai referensi tiap klip.",
    "Rekam narasi pakai suara sendiri di tempat sunyi, atau pakai teks-ke-suara (TTS).",
    "Edit di CapCut: susun 4 klip, masukkan narasi, musik tegang pelan, dan efek suara jumpscare di adegan 3.",
    "Tambahkan teks judul di awal dan teks penutup di akhir. Ekspor 1080x1920 untuk TikTok/Reels/Shorts.",
    "Upload dengan judul menarik + tandai konten buatan AI bila platform memintanya.",
    "Balas komentar penonton, catat tema yang paling ramai untuk film berikutnya.",
]

TAHAP = ["PEMBUKA (0:00-0:10)", "TEROR NAIK (0:10-0:30)",
         "PUNCAK (0:30-0:45)", "PENUTUP (0:45-1:00)"]

# Film contoh di tab Film: slideshow gambar + subtitle + audio ambient.
# SENGAJA bukan pemutar video: provider video ffpyplayer crash native
# (gambar putih lalu aplikasi keluar) di HP kelas bawah armeabi-v7a
# pada v0.1.1. Slideshow gambar biasa aman di semua perangkat.
FILM_JUDUL = "BISIKAN DARI DASAR SUMUR"
FILM_DURASI_PER_ADEGAN = 6  # detik; 4 adegan = 24 detik
FILM_ADEGAN = [
    ("adegan1.jpg",
     "Malam, hujan gerimis. Raka pulang ke rumah warisan neneknya di Bogor."),
    ("adegan2.jpg",
     "Nenek selalu bilang: jangan pernah jawab kalau sumur itu memanggil namamu."),
    ("adegan3.jpg",
     "\"Raka... tolong Nenek...\" Di permukaan air, wajah perempuan menatap balik."),
    ("adegan4.jpg",
     "Sosok itu sudah berdiri di belakangnya. Kalau sumur memanggil namamu, jangan dijawab."),
]


def buat_film(tema, tokoh, akhir, rng=None):
    """Susun naskah film dari template variasi. Murni, bisa diuji."""
    rng = rng or random
    nama, peran = TOKOH[tokoh]
    data = TEMA[tema]
    judul = rng.choice(data["judul"])
    logline = rng.choice(data["logline"]).format(nama=nama, peran=peran)
    adegan = []
    for variasi in data["adegan"]:
        narasi, prompt = rng.choice(variasi)
        adegan.append((narasi.format(nama=nama, peran=peran), prompt))
    narasi, prompt = rng.choice(AKHIR[akhir])
    adegan.append((narasi.format(nama=nama, peran=peran), prompt))
    baris = [judul, "", "LOGLINE: " + logline, ""]
    for i, (narasi, prompt) in enumerate(adegan):
        baris.append("ADEGAN %d - %s" % (i + 1, TAHAP[i]))
        baris.append(narasi)
        baris.append("Prompt video: " + prompt)
        baris.append("")
    return "\n".join(baris).strip()


# ---------------------------------------------------------------- UI

def _btn(text, color=RED, height="52dp", font_size="16sp"):
    return Button(text=text, font_size=font_size, bold=True, color=WHITE,
                  background_normal="", background_down="",
                  background_color=color, size_hint_y=None, height=height)


def _label(text, size="15sp", color=WHITE, bold=False):
    lbl = Label(text=text, font_size=size, color=color, bold=bold,
                halign="left", valign="top", size_hint_y=None)
    lbl.bind(width=lambda w, v: setattr(w, "text_size", (v, None)))
    lbl.bind(texture_size=lambda w, v: setattr(w, "height", v[1] + 8))
    return lbl


def _spinner(values, default):
    return Spinner(text=default, values=values, font_size="16sp",
                   color=WHITE, background_normal="", background_down="",
                   background_color=PANEL, size_hint_y=None, height="52dp")


class HororKuApp(App):
    title = "HororKu"

    def _data_path(self):
        env = os.environ.get("HORORKU_DATA_PATH")
        if env:
            return env
        return os.path.join(self.user_data_dir, "hororku.json")

    def _load_data(self):
        self.data = {"checklist": [False] * len(CHECKLIST_ITEMS)}
        try:
            with open(self._data_path(), encoding="utf-8") as fh:
                stored = json.load(fh)
            cek = stored.get("checklist") or []
            self.data["checklist"] = [
                bool(cek[i]) if i < len(cek) else False
                for i in range(len(CHECKLIST_ITEMS))]
        except Exception:
            pass

    def _save_data(self):
        try:
            os.makedirs(os.path.dirname(self._data_path()) or ".",
                        exist_ok=True)
            with open(self._data_path(), "w", encoding="utf-8") as fh:
                json.dump(self.data, fh)
        except Exception:
            pass

    def build(self):
        Window.clearcolor = BG
        self._load_data()
        root = BoxLayout(orientation="vertical")
        with root.canvas.before:
            Color(*BG)
            self._bg_rect = Rectangle(pos=root.pos, size=root.size)
        root.bind(pos=lambda w, v: setattr(self._bg_rect, "pos", v),
                  size=lambda w, v: setattr(self._bg_rect, "size", v))

        header = Label(text="HororKu", font_size="24sp", bold=True,
                       color=WHITE, size_hint_y=None, height="54dp")
        root.add_widget(header)
        root.add_widget(Label(
            text="Generator film horor pendek - 100% lokal, tanpa internet",
            font_size="13sp", color=DIM, size_hint_y=None, height="24dp"))

        self.panels = {}
        self.content = BoxLayout(orientation="vertical")
        root.add_widget(self.content)
        self.panels["buat"] = self._tab_buat()
        self.panels["film"] = self._tab_film()
        self.panels["contoh"] = self._tab_contoh()
        self.panels["checklist"] = self._tab_checklist()

        nav = BoxLayout(orientation="horizontal", size_hint_y=None,
                        height="58dp", spacing=4, padding=4)
        self.nav_buttons = {}
        for key, text in [("buat", "Buat Film"), ("film", "Film"),
                          ("contoh", "Contoh"),
                          ("checklist", "Checklist")]:
            btn = _btn(text, color=PANEL, height="50dp")
            btn.bind(on_press=lambda _b, k=key: self._show_tab(k))
            self.nav_buttons[key] = btn
            nav.add_widget(btn)
        root.add_widget(nav)
        self._show_tab("buat")
        return root

    def _show_tab(self, key):
        if key != "film":
            self._film_jeda()
        self.content.clear_widgets()
        self.content.add_widget(self.panels[key])
        for k, btn in self.nav_buttons.items():
            btn.background_color = RED if k == key else PANEL
        self.current_tab = key

    def _scroll(self, inner):
        sv = ScrollView()
        sv.add_widget(inner)
        return sv

    def _tab_buat(self):
        box = BoxLayout(orientation="vertical", spacing=8, padding=12,
                        size_hint_y=None)
        box.bind(minimum_height=box.setter("height"))
        box.add_widget(_label("Tema film", bold=True))
        self.tema_spinner = _spinner(list(TEMA.keys()), "Sumur tua")
        box.add_widget(self.tema_spinner)
        box.add_widget(_label("Tokoh utama", bold=True))
        self.tokoh_spinner = _spinner(list(TOKOH.keys()),
                                      "Pemuda pulang kampung")
        box.add_widget(self.tokoh_spinner)
        box.add_widget(_label("Akhir cerita", bold=True))
        self.akhir_spinner = _spinner(list(AKHIR.keys()), "Jumpscare")
        box.add_widget(self.akhir_spinner)
        buat = _btn("BUAT FILM HOROR")
        buat.bind(on_press=lambda _b: self._on_buat())
        box.add_widget(buat)
        self.hasil_status = _label(
            "Tekan BUAT FILM HOROR, naskahnya muncul di bawah. "
            "Tekan lagi untuk variasi lain.", color=DIM)
        box.add_widget(self.hasil_status)
        self.hasil_text = TextInput(
            text="", readonly=True, font_size="15sp",
            background_color=PANEL, foreground_color=WHITE,
            size_hint_y=None, height="420dp")
        box.add_widget(self.hasil_text)
        salin = _btn("SALIN NASKAH", color=RED_DARK)
        salin.bind(on_press=lambda _b: self._on_salin())
        box.add_widget(salin)
        return self._scroll(box)

    def _tab_film(self):
        box = BoxLayout(orientation="vertical", spacing=8, padding=12)
        box.add_widget(_label(FILM_JUDUL, size="20sp", bold=True))
        box.add_widget(_label(
            "Film contoh 24 detik, dibuat dari naskah dan prompt "
            "yang dihasilkan aplikasi ini (tab Buat Film, tema "
            "Sumur tua). Tonton langsung di sini, tanpa internet.",
            color=DIM))
        dasar = os.path.dirname(os.path.abspath(__file__))
        stage = FloatLayout()
        # Empat gambar ditumpuk sejak awal (sudah ter-decode) supaya
        # pergantian adegan tidak berkedip putih; yang tampil diatur
        # lewat opacity.
        self.film_images = []
        for nama_file, _sub in FILM_ADEGAN:
            img = KivyImage(source=os.path.join(dasar, nama_file),
                            fit_mode="contain",
                            size_hint=(1, 1), pos_hint={"x": 0, "y": 0},
                            opacity=0, disabled=True)
            stage.add_widget(img)
            self.film_images.append(img)
        box.add_widget(stage)
        self.film_subtitle = _label("", size="16sp", bold=True)
        box.add_widget(self.film_subtitle)
        self.film_progress = ProgressBar(
            max=len(FILM_ADEGAN) * FILM_DURASI_PER_ADEGAN, value=0,
            size_hint_y=None, height="14dp")
        box.add_widget(self.film_progress)
        row = BoxLayout(orientation="horizontal", size_hint_y=None,
                        height="52dp", spacing=8)
        self.btn_putar = _btn("PUTAR")
        self.btn_putar.bind(on_press=lambda _b: self._on_putar())
        row.add_widget(self.btn_putar)
        btn_ulang = _btn("ULANG DARI AWAL", color=RED_DARK)
        btn_ulang.bind(on_press=lambda _b: self._on_ulang())
        row.add_widget(btn_ulang)
        box.add_widget(row)
        self.film_status = _label(
            "Tekan PUTAR. Suara ambient hujan dan drone pelan, "
            "pakai earphone biar terasa.", color=DIM)
        box.add_widget(self.film_status)
        self.film_idx = 0
        self.film_elapsed = 0.0  # detik di adegan berjalan
        self.film_playing = False
        self._film_event = None
        self._film_sound = None
        self._film_sound_pos = 0.0
        self._film_tampil(0)
        return box

    def _film_tampil(self, idx):
        self.film_idx = idx
        for i, img in enumerate(self.film_images):
            img.opacity = 1 if i == idx else 0
        self.film_subtitle.text = FILM_ADEGAN[idx][1]
        self.film_progress.value = (
            idx * FILM_DURASI_PER_ADEGAN + self.film_elapsed)

    def _film_status_putar(self):
        total = len(FILM_ADEGAN) * FILM_DURASI_PER_ADEGAN
        detik = int(self.film_idx * FILM_DURASI_PER_ADEGAN
                    + self.film_elapsed)
        self.film_status.text = "Memutar: adegan %d/%d - detik %d/%d" % (
            self.film_idx + 1, len(FILM_ADEGAN), detik, total)

    def _film_tick(self, dt):
        try:
            self.film_elapsed += dt
            if self.film_elapsed >= FILM_DURASI_PER_ADEGAN:
                if self.film_idx >= len(FILM_ADEGAN) - 1:
                    self._film_selesai()
                    return
                self.film_elapsed = 0.0
                self._film_tampil(self.film_idx + 1)
            else:
                self.film_progress.value = (
                    self.film_idx * FILM_DURASI_PER_ADEGAN
                    + self.film_elapsed)
            self._film_status_putar()
        except Exception:
            pass

    def _film_audio_mulai(self, dari_awal=False):
        """Putar ambient; kegagalan audio tidak boleh mengganggu film.

        Dipanggil TERPISAH lewat Clock setelah UI berubah, supaya
        SoundLoader yang lambat/menggantung di Android tidak membekukan
        tombol PUTAR sebelum status sempat tampil.
        """
        try:
            if self._film_sound is None:
                from kivy.core.audio import SoundLoader
                path = os.path.join(
                    os.path.dirname(os.path.abspath(__file__)),
                    "ambient.ogg")
                self._film_sound = SoundLoader.load(path)
            if self._film_sound is None:
                return
            self._film_sound.stop()
            self._film_sound.play()
            pos = 0.0 if dari_awal else self._film_sound_pos
            if pos > 0:
                try:
                    self._film_sound.seek(pos)
                except Exception:
                    pass
        except Exception:
            self._film_sound = None

    def _film_audio_jeda(self):
        try:
            if self._film_sound is not None:
                pos = self._film_sound.get_pos()
                if pos and pos > 0:
                    self._film_sound_pos = pos
                self._film_sound.stop()
        except Exception:
            pass

    def _film_mulai(self, dari_awal=False):
        # 1) UI berubah SEKETIKA, sebelum hal lain apa pun.
        self.film_playing = True
        self.btn_putar.text = "JEDA"
        self._film_status_putar()
        # 2) Timer adegan.
        try:
            if self._film_event is not None:
                self._film_event.cancel()
            self._film_event = Clock.schedule_interval(
                self._film_tick, 0.25)
        except Exception:
            self._film_event = None
        # 3) Audio belakangan, di frame berikutnya, terbungkus total.
        try:
            Clock.schedule_once(
                lambda _dt: self._film_audio_mulai(dari_awal), 0.5)
        except Exception:
            pass

    def _film_jeda(self):
        if not getattr(self, "film_playing", False):
            return
        self.film_playing = False
        try:
            self.btn_putar.text = "PUTAR"
        except Exception:
            pass
        try:
            if self._film_event is not None:
                self._film_event.cancel()
                self._film_event = None
        except Exception:
            pass
        self._film_audio_jeda()

    def _film_selesai(self):
        self._film_jeda()
        self.film_elapsed = float(FILM_DURASI_PER_ADEGAN)
        self.film_progress.value = self.film_progress.max
        self._film_sound_pos = 0.0
        self.film_status.text = (
            "Selesai. Tekan ULANG DARI AWAL untuk menonton lagi.")

    def _on_putar(self):
        # Status berubah pada baris pertama: pengguna langsung melihat
        # tombolnya merespons, apa pun yang terjadi sesudahnya.
        try:
            if self.film_playing:
                self.film_status.text = "Jeda. Tekan PUTAR untuk lanjut."
                self._film_jeda()
            else:
                if (self.film_idx >= len(FILM_ADEGAN) - 1
                        and self.film_elapsed >= FILM_DURASI_PER_ADEGAN):
                    return self._on_ulang()
                self.film_status.text = "Memutar..."
                self._film_mulai()
        except Exception as exc:  # jangan pernah gagal diam-diam
            self.film_status.text = "Gagal memutar: %s" % exc
        return True

    def _on_ulang(self):
        try:
            self.film_status.text = "Memutar dari awal..."
            self.film_elapsed = 0.0
            self._film_sound_pos = 0.0
            self._film_tampil(0)
            self._film_mulai(dari_awal=True)
        except Exception as exc:
            self.film_status.text = "Gagal memutar: %s" % exc
        return True

    def _tab_contoh(self):
        box = BoxLayout(orientation="vertical", spacing=8, padding=12,
                        size_hint_y=None)
        box.bind(minimum_height=box.setter("height"))
        box.add_widget(_label("Contoh film pertama", size="18sp", bold=True))
        box.add_widget(_label(
            "Begini bentuk naskah yang dihasilkan HororKu. "
            "Prompt videonya ditempel ke Kling/Dreamina.", color=DIM))
        teks = TextInput(text=CONTOH_TEKS, readonly=True, font_size="15sp",
                         background_color=PANEL, foreground_color=WHITE,
                         size_hint_y=None, height="560dp")
        box.add_widget(teks)
        return self._scroll(box)

    def _tab_checklist(self):
        box = BoxLayout(orientation="vertical", spacing=8, padding=12,
                        size_hint_y=None)
        box.bind(minimum_height=box.setter("height"))
        box.add_widget(_label("Checklist produksi", size="18sp", bold=True))
        box.add_widget(_label(
            "Dari naskah sampai upload. Centang tersimpan otomatis.",
            color=DIM))
        self.checkboxes = []
        for i, item in enumerate(CHECKLIST_ITEMS):
            row = BoxLayout(orientation="horizontal", size_hint_y=None,
                            height="64dp", spacing=6)
            cb = CheckBox(active=self.data["checklist"][i],
                          size_hint_x=None, width="44dp")
            cb.bind(active=lambda _c, v, idx=i: self._on_check(idx, v))
            self.checkboxes.append(cb)
            row.add_widget(cb)
            row.add_widget(_label(item))
            box.add_widget(row)
        return self._scroll(box)

    # ------------------------------------------------------------ aksi
    def _on_buat(self):
        naskah = buat_film(self.tema_spinner.text,
                           self.tokoh_spinner.text,
                           self.akhir_spinner.text)
        self.hasil_text.text = naskah
        self.hasil_text.cursor = (0, 0)
        self.hasil_text.scroll_y = 0
        judul = naskah.splitlines()[0]
        self.hasil_status.text = (
            "Film \"%s\" jadi. Salin naskahnya, lalu ikuti tab Checklist."
            % judul)
        return True

    def _on_salin(self):
        if not self.hasil_text.text.strip():
            self.hasil_status.text = "Buat filmnya dulu, baru salin."
            return False
        try:
            Clipboard.copy(self.hasil_text.text)
            self.hasil_status.text = "Naskah tersalin. Tempel di catatanmu."
            return True
        except Exception:
            self.hasil_status.text = (
                "Salin otomatis gagal di perangkat ini; "
                "tekan lama teksnya lalu pilih Salin.")
            return False

    def _on_check(self, idx, value):
        self.data["checklist"][idx] = bool(value)
        self._save_data()


if __name__ == "__main__":
    HororKuApp().run()
