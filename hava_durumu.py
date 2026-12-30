"""Sol menünün en altında hava durumu (Open-Meteo, API anahtarı gerekmez)."""
import json
import threading
from urllib.request import urlopen

from PyQt5.QtCore import Qt, QTimer, pyqtSignal
from PyQt5.QtWidgets import QLabel

SEHIR = "Kütahya"
URL = ("https://api.open-meteo.com/v1/forecast"
       "?latitude=39.42&longitude=29.98"
       "&current=temperature_2m,weather_code")


def durum_metni(kod):
    if kod == 0:
        return "☀ Açık"
    if kod <= 3:
        return "⛅ Bulutlu"
    if kod <= 48:
        return "🌫 Sisli"
    if kod <= 67:
        return "🌧 Yağmurlu"
    if kod <= 77:
        return "❄ Karlı"
    if kod <= 82:
        return "🌦 Sağanak"
    if kod <= 86:
        return "🌨 Kar sağanağı"
    return "⛈ Fırtına"


class HavaDurumu(QLabel):
    sonuc = pyqtSignal(str)

    def __init__(self, menu):
        super().__init__(menu)
        self.setAlignment(Qt.AlignCenter)
        self.setStyleSheet(
            "QLabel { background: #e8b4cc; color: #6e2c50; border: none;"
            " border-radius: 14px; font-size: 14px; font-weight: bold; padding: 6px; }")
        self.setText("Hava durumu yükleniyor...")

        if menu.layout() is not None:
            menu.layout().addWidget(self)
        else:
            self.setGeometry(20, menu.height() - 110, menu.width() - 40, 80)

        self.sonuc.connect(self.setText)
        self.zamanlayici = QTimer(self)
        self.zamanlayici.timeout.connect(self.yenile)
        self.zamanlayici.start(15 * 60 * 1000)    # 15 dakikada bir
        self.yenile()

    def yenile(self):
        # Arayüz donmasın diye istek arka planda yapılır
        threading.Thread(target=self._getir, daemon=True).start()

    def _getir(self):
        try:
            with urlopen(URL, timeout=10) as cevap:
                veri = json.load(cevap)["current"]
            metin = (f"{SEHIR}  {round(veri['temperature_2m'])}°C\n"
                     f"{durum_metni(veri['weather_code'])}")
        except Exception as hata:
            print("Hava durumu hatası:", hata)
            metin = "Hava durumu alınamadı"
        self.sonuc.emit(metin)