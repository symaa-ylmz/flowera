class Musteri:
    def __init__(self, ad, soyad, telefon):
        self.ad = ad
        self.soyad = soyad
        self.telefon = telefon

    def tam_ad(self):
        return f"{self.ad} {self.soyad}"

    def sozluge_cevir(self):
        return {
            "ad": self.ad,
            "soyad": self.soyad,
            "telefon": self.telefon
        }