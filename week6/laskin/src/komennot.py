class Summa:
    def __init__(self, sovelluslogiikka, lue_syote):
        self._sovelluslogiikka = sovelluslogiikka
        self._lue_syote = lue_syote
        self._edellinen_arvo = 0

    def suorita(self):
        self._edellinen_arvo = self._sovelluslogiikka.arvo()
        self._sovelluslogiikka.plus(self._lue_arvo())

    def kumoa(self):
        self._sovelluslogiikka.aseta_arvo(self._edellinen_arvo)

    def _lue_arvo(self):
        try:
            return int(self._lue_syote())
        except Exception:
            return 0


class Erotus:
    def __init__(self, sovelluslogiikka, lue_syote):
        self._sovelluslogiikka = sovelluslogiikka
        self._lue_syote = lue_syote
        self._edellinen_arvo = 0

    def suorita(self):
        self._edellinen_arvo = self._sovelluslogiikka.arvo()
        self._sovelluslogiikka.miinus(self._lue_arvo())

    def kumoa(self):
        self._sovelluslogiikka.aseta_arvo(self._edellinen_arvo)

    def _lue_arvo(self):
        try:
            return int(self._lue_syote())
        except Exception:
            return 0


class Nollaus:
    def __init__(self, sovelluslogiikka, lue_syote=None):
        self._sovelluslogiikka = sovelluslogiikka
        self._lue_syote = lue_syote
        self._edellinen_arvo = 0

    def suorita(self):
        self._edellinen_arvo = self._sovelluslogiikka.arvo()
        self._sovelluslogiikka.nollaa()

    def kumoa(self):
        self._sovelluslogiikka.aseta_arvo(self._edellinen_arvo)
