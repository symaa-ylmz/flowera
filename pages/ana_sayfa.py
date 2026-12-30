"""Ana sayfa: özet kartları, bugünün randevuları ve haftalık doluluk grafiği."""
from datetime import date, timedelta

from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.figure import Figure
from PyQt5.QtWidgets import QVBoxLayout, QWidget

from arayuz import satir_ekle, tabloyu_hazirla
from kurallar import DURUM_BEKLIYOR, DURUM_IPTAL, DURUM_TAMAMLANDI, gunluk_doluluk

MURDUM = "#8e3a68"
PEMBE = "#e8b4cc"
GUNLER = ["Pzt", "Sal", "Çar", "Per", "Cum", "Cmt", "Paz"]


class HaftalikGrafik:
    """Matplotlib ile çizilen haftalık doluluk sütun grafiği."""

    def __init__(self, alan):
        self.figur = Figure(figsize=(5, 2.5), facecolor="white", edgecolor=PEMBE, linewidth=2)
        self.tuval = FigureCanvas(self.figur)
        self.eksen = self.figur.add_subplot(111)
        QVBoxLayout(alan).addWidget(self.tuval)

    def ciz(self, gunler, doluluk):
        ax = self.eksen
        ax.clear()
        ax.set_facecolor("white")

        # Doluluk arttıkça renk koyulaşsın
        tonlar = LinearSegmentedColormap.from_list("flowera", [PEMBE, "#b8628f", "#5c1f45"])
        en_az, en_cok = min(doluluk), max(doluluk)
        renkler = [tonlar((d - en_az) / (en_cok - en_az or 1)) for d in doluluk]
        cubuklar = ax.bar(gunler, doluluk, color=renkler, width=0.6)
        ax.bar_label(cubuklar, fmt="%d%%", color=MURDUM, fontsize=8)

        ax.set_ylim(0, 110)
        ax.set_yticks([])
        ax.tick_params(axis="x", colors=MURDUM, length=0)
        ax.spines[["top", "right", "left"]].set_visible(False)
        ax.spines["bottom"].set_color(PEMBE)
        self.figur.tight_layout()
        self.tuval.draw()


class AnaSayfa:
    def __init__(self, pencere, db):
        self.pencere = pencere
        self.db = db
        self.widget = pencere.frame_icerik            # sayfa yığınına eklenecek bölüm
        self.tablo = pencere.table_bugunun_randevulari
        tabloyu_hazirla(self.tablo)
        self.grafik = HaftalikGrafik(pencere.findChild(QWidget, "widget_haftalik_grafik"))

    def yetki_ayarla(self, gelir_gorsun):
        """Günlük Gelir kartını sadece yönetici görür."""
        tutar = self.pencere.lbl_gunluk_gelir_sayi
        kart = tutar.parentWidget()        # tutarın içinde durduğu kart
        if kart is self.widget:            # tutar bir kartın içinde değilse sayfayı gizleme
            print("Uyarı: gelir tutarı bir kartın içinde değil.")
            tutar.setVisible(gelir_gorsun)
        else:
            kart.setVisible(gelir_gorsun)

    def yenile(self):
        """Kartları, bugünün randevu listesini ve haftalık grafiği veritabanından tazeler."""
        bugun = date.today().strftime("%Y-%m-%d")
        randevular = self.db.randevu_listele()
        bugunkuler = [r for r in randevular if r.tarih == bugun and r.durum != DURUM_IPTAL]
        bekleyen = sum(1 for r in randevular if r.durum == DURUM_BEKLIYOR)
        gelir = sum(r.ucret for r in bugunkuler if r.durum == DURUM_TAMAMLANDI)

        p = self.pencere
        p.lbl_randevu_sayi.setText(str(len(bugunkuler)))
        p.lbl_musteri_sayi.setText(str(len(self.db.musteri_adlari())))
        p.lbl_bekleyen_randevu_sayi.setText(str(bekleyen))
        p.lbl_gunluk_gelir_sayi.setText("₺" + f"{gelir:,.0f}".replace(",", "."))

        self.tablo.setRowCount(0)
        for r in sorted(bugunkuler, key=lambda r: r.saat):
            satir_ekle(self.tablo, [r.saat, r.musteri_adi, r.hizmet_adi])

        self._grafigi_guncelle(randevular)

    def _grafigi_guncelle(self, randevular):
        bugun = date.today()
        pazartesi = bugun - timedelta(days=bugun.weekday())
        aktif = self.db.aktif_personel_sayisi()
        doluluk = [gunluk_doluluk(randevular, (pazartesi + timedelta(days=i)).strftime("%Y-%m-%d"), aktif)
                   for i in range(7)]
        self.grafik.ciz(GUNLER, doluluk)
