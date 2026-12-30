"""Arayüz yardımcıları: .ui dosyası yükleme ve tablo işlemleri."""
import re
from pathlib import Path

from PyQt5 import uic
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QBrush, QColor, QPainter
from PyQt5.QtWidgets import (QAbstractItemView, QGraphicsScene, QGraphicsView, QLabel,
                             QPushButton, QTableWidgetItem)


def ui_yukle(yol):
    """Qt Designer (Qt 6 tarzı) uzun enum adlarını PyQt5'in anlayacağı hale getirip dosyayı yükler."""
    dosya = Path(yol)
    metin = dosya.read_text(encoding="utf-8")
    duzeltilmis = re.sub(r"(\w+)::\w+::(\w+)", r"\1::\2", metin)
    if duzeltilmis != metin:
        dosya.write_text(duzeltilmis, encoding="utf-8")
    return uic.loadUi(str(dosya))


def tabloyu_hazirla(tablo):
    """Tabloyu boşaltır, hücrelerin elle düzenlenmesini kapatır, satır seçimini açar."""
    tablo.setRowCount(0)
    tablo.setEditTriggers(QAbstractItemView.NoEditTriggers)
    tablo.setSelectionBehavior(QAbstractItemView.SelectRows)


def satir_ekle(tablo, bilgiler):
    """Tablonun sonuna bir satır ekler. bilgiler: sütun metinlerinin listesi."""
    satir = tablo.rowCount()
    tablo.insertRow(satir)
    for sutun, deger in enumerate(bilgiler):
        tablo.setItem(satir, sutun, QTableWidgetItem(str(deger)))


class TiklanabilirEtiket(QLabel):
    tiklandi = pyqtSignal()

    def mousePressEvent(self, olay):
        if olay.button() == Qt.LeftButton:
            self.tiklandi.emit()
        super().mousePressEvent(olay)


def kullanici_paneli_ekle(ust, cikis_fonksiyonu, hesap_fonksiyonu=None):
    """Verilen sayfanın sağ üst köşesine kullanıcı adı, rolü ve Çıkış Yap butonu koyar.
    Giriş yapan kişinin bilgisini yazmak için dönen etiketin setText'i kullanılır."""
    genislik = ust.width()
    etiket = TiklanabilirEtiket("", ust)
    if hesap_fonksiyonu is not None:
        etiket.tiklandi.connect(hesap_fonksiyonu)
        etiket.setCursor(Qt.PointingHandCursor)
        etiket.setToolTip("Hesap ayarlarını aç")
    etiket.setGeometry(genislik - 350, 18, 230, 55)
    etiket.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
    etiket.setStyleSheet("background: transparent; color: #8e3a68; font-weight: bold; font-size: 10pt;")
    buton = QPushButton("Çıkış Yap", ust)
    buton.setGeometry(genislik - 105, 27, 90, 36)
    buton.setCursor(Qt.PointingHandCursor)
    buton.setStyleSheet(
        "QPushButton { background-color: #f2cfe0; color: #8e3a68; border: 1px solid #e8b4cc;"
        " border-radius: 10px; font-weight: bold; }"
        "QPushButton:hover { background-color: #e8b4cc; }")
    buton.clicked.connect(cikis_fonksiyonu)
    etiket.show()
    buton.show()
    return etiket


class OlcekliGorunum(QGraphicsView):
    """Pencere büyüyünce (tam ekran) içindeki bütün tasarımı pencere boyuna göre büyütür."""

    def __init__(self, icerik, oran_korunsun=False):
        super().__init__()
        self.oran_korunsun = oran_korunsun
        sahne = QGraphicsScene(self)
        sahne.addWidget(icerik)
        self.setScene(sahne)
        self.setFrameShape(QGraphicsView.NoFrame)
        self.setBackgroundBrush(QBrush(QColor("#f9e6ee")))
        self.setRenderHints(QPainter.Antialiasing | QPainter.TextAntialiasing
                            | QPainter.SmoothPixmapTransform)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)

    def resizeEvent(self, olay):
        super().resizeEvent(olay)
        oran = Qt.KeepAspectRatio if self.oran_korunsun else Qt.IgnoreAspectRatio
        self.fitInView(self.sceneRect(), oran)


def pencereyi_olceklendir(pencere, oran_korunsun=False):
    """Ana pencerenin içeriğini OlcekliGorunum içine alır."""
    pencere.setCentralWidget(OlcekliGorunum(pencere.takeCentralWidget(), oran_korunsun))
