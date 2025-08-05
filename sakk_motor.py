import copy
import bábuk

def keres_bábut(bábuk_lista, típus, x=None, y=None, szin=None, szűrés=None):
    if típus == 0:
        return next((babu for babu in bábuk_lista
                     if (x is None or babu.x == x)
                     and (y is None or babu.y == y)
                     and (szin is None or babu.szin == szin)
                     and (szűrés(babu) if szűrés else True)
                     ), None)
    else:
        return next((babu for babu in bábuk_lista
                     if isinstance(babu, típus)
                     and (x is None or babu.x == x)
                     and (y is None or babu.y == y)
                     and (szin is None or babu.szin == szin)
                     and (szűrés(babu) if szűrés else True)
                     ), None)
class SakkMotor():
    def __init__(self):
        self.aktív_bábú = None
        self.bábu_lép = False
        self.sakott_adó_bábú = None
        self.sakkban_van = False
        self.átalakulás_történik = False
        self.bábuk_lista = [bábuk.Bástya(1, 1, "v"), bábuk.Huszár(2, 1, "v"), bábuk.Futó(3, 1, "v"),
                            bábuk.Vezér(4, 1, "v"), bábuk.Király(5, 1, "v"), bábuk.Futó(6, 1, "v"),
                            bábuk.Huszár(7, 1, "v"), bábuk.Bástya(8, 1, "v"), bábuk.Gyalog(1, 2, "v"),
                            bábuk.Gyalog(2, 2, "v"), bábuk.Gyalog(3, 2, "v"), bábuk.Gyalog(4, 2, "v"),
                            bábuk.Gyalog(5, 2, "v"), bábuk.Gyalog(6, 2, "v"), bábuk.Gyalog(7, 2, "v"),
                            bábuk.Gyalog(8, 2, "v"), bábuk.Bástya(1, 8, "s"), bábuk.Huszár(2, 8, "s"),
                            bábuk.Futó(3, 8, "s"), bábuk.Vezér(4, 8, "s"), bábuk.Király(5, 8, "s"),
                            bábuk.Futó(6, 8, "s"), bábuk.Huszár(7, 8, "s"), bábuk.Bástya(8, 8, "s"),
                            bábuk.Gyalog(1, 7, "s"), bábuk.Gyalog(2, 7, "s"), bábuk.Gyalog(3, 7, "s"),
                            bábuk.Gyalog(4, 7, "s"), bábuk.Gyalog(5, 7, "s"), bábuk.Gyalog(6, 7, "s"),
                            bábuk.Gyalog(7, 7, "s"), bábuk.Gyalog(8, 7, "s"), ]
        self.aktiv_játékos = "v"
        self.aktív_bábú = ""
        self.hova_léphet = ""

    def lépsés(self, i, j):
        if (isinstance(self.aktív_bábú, bábuk.Király) and self.aktív_bábú.sáncolhat_e
                and (j == 7 or j == 3) and any("?" in lépés for lépés in self.hova_léphet)):
            self.sáncolás(self.aktív_bábú.szin, j)
        for item in self.hova_léphet:
            ütés = "+" in item
            x, y = map(int, item.replace("+", "").replace("?", "").split(','))
            if x == j and y == i:
                if ütés:
                    # Megkeressük, hogy van-e bábu az adott x, y helyen
                    bábu_ott = keres_bábut(self.bábuk_lista, 0, x, y)

                    # Ellenőrizzük az en passant szabályt is
                    en_passant_bábu = keres_bábut(self.bábuk_lista, bábuk.Gyalog, x,
                                                  (y - 1 if self.aktiv_játékos == "v" else y + 1))

                    # Ha van en passant üthető gyalog, azt töröljük
                    if en_passant_bábu and en_passant_bábu.en_passant:
                        self.leütött_bábuk_kirás(en_passant_bábu, self.aktiv_játékos)
                        self.bábuk_lista.remove(en_passant_bábu)

                    # Ha egyéb ütés történt, akkor töröljük azt a bábut
                    if bábu_ott:
                        self.leütött_bábuk_kirás(bábu_ott, self.aktiv_játékos)
                        self.bábuk_lista.remove(bábu_ott)

                self.aktív_bábú.mozog(x, y)
                if isinstance(self.aktív_bábú, bábuk.Gyalog) or ütés:
                    self.állást_történelem.clear()
                állás = self.állás_azonositó()  # egyedi string
                self.állást_történelem[állás] += 1
                if self.állást_történelem[állás] == 3:
                    self.aktív_bábú = None
                    self.bábu_lép = False
                    self.játék_indit()
                    return "háromszor ismételt állás"

                if not isinstance(self.aktív_bábú, bábuk.Gyalog) and not ütés:

                    self.lépés_számláló += 1
                    if self.lépés_számláló == 50:
                        self.aktív_bábú = None
                        self.bábu_lép = False
                        self.játék_indit()
                        return "ötven lépés szabály"
                        
                else:
                    self.lépés_számláló = 0
                self.sakkban_van = False
                self.sakott_adó_bábú = None
                self.sakk()
                for index, item, in enumerate(self.bábuk_lista):
                    if isinstance(item, bábuk.Gyalog) and item != self.aktív_bábú:
                        item.en_passant = False
                self.aktív_bábú.x = x
                self.aktív_bábú.y = y
                if isinstance(self.aktív_bábú, bábuk.Gyalog) and (
                        self.aktív_bábú.y == 8 or self.aktív_bábú.y == 1):
                    self.átalakulás_történik = True
                    self.átalakul()
                    return
                self.aktiv_játékos = "s" if self.aktiv_játékos == "v" else "v"
                if self.sakkban_van and self.matt_e(self.aktiv_játékos):
                    self.tábla.destroy()
                    self.játék_vége = True
                    pass

                elif self.patt_e(self.aktiv_játékos):
                    self.aktív_bábú = None
                    self.bábu_lép = False
                    self.játék_indit()
                    return "patt"

                break

        self.aktív_bábú = None
        self.bábu_lép = False
        self.tábla_frisités()
        j = self.betü(j)
        # tkinter.messagebox.showinfo("szia", f"{i} {j}")

    def leütött_bábuk_kirás(self, bábu, szin):
        típus = type(bábu)
        érték = self.bábu_értékek.get(típus)
        print(érték)
        if szin == "v":
            self.fehér_előnye += érték
            self.világos_által_leütött_bábuk_listálya.append(típus)
        else:
            self.fehér_előnye -= érték
            self.sötét_által_leütött_bábuk_listálya.append(típus)

    def sáncolás_megjelenítés_feltétel(self, x, y, oldal):
        király = keres_bábut(self.bábuk_lista, bábuk.Király, szin=self.aktív_bábú.szin)
        pozíciók = {3: (1, 4), 7: (8, 6)}
        eredeti_x, új_x = pozíciók.get(oldal, (None, None))
        if eredeti_x is None or self.sakba_van_e(self.aktiv_játékos, új_x, y, király) or self.sakba_van_e(self.aktiv_játékos, 5, y):
            return False

        bástya = keres_bábut(self.bábuk_lista, bábuk.Bástya, eredeti_x, y, self.aktív_bábú.szin,
                             lambda b: not b.mozgot_e)
        return bástya and f"{új_x},{y}" in self.hova_léphet

    def átalakulás(self, uj_bábu):
        x, y, szin = self.aktív_bábú.x, self.aktív_bábú.y, self.aktív_bábú.szin
        self.bábuk_lista.remove(self.aktív_bábú)
        match uj_bábu:
            case "huszár":
                self.bábuk_lista.append(bábuk.Huszár(x, y, szin))
            case "bástya":
                self.bábuk_lista.append(bábuk.Bástya(x, y, szin))
            case "futó":
                self.bábuk_lista.append(bábuk.Futó(x, y, szin))
            case "vezér":
                self.bábuk_lista.append(bábuk.Vezér(x, y, szin))

        for babu in self.bábuk_lista:
            if babu.x == x and babu.y == y and babu.szin == self.aktiv_játékos:
                self.aktív_bábú = babu
        self.sakk()
        self.aktiv_játékos = "s" if self.aktiv_játékos == "v" else "v"
        self.választó.destroy()
        self.átalakulás_történik = False
        for sor in self.mezök:
            for gomb in sor:
                gomb.config(state="normal")
        if self.sakkban_van and self.matt_e(self.aktiv_játékos):
            self.tábla.destroy()
            self.játék_vége = True
            pass
        self.aktív_bábú = None
        self.bábu_lép = False
        self.tábla_frisités()

    def sáncolás(self, szin, oldal):
        # oldalhoz tartozó pozíciók: (bástya_eredeti_x, új_x)
        oldal_adatok = {
            7: (8, 6),  # rövid sánc
            3: (1, 4)  # hosszú sánc
        }

        if oldal in oldal_adatok:
            eredeti_x, új_x = oldal_adatok[oldal]
            bástya = keres_bábut(self.bábuk_lista, bábuk.Bástya, eredeti_x, y=(1 if self.aktiv_játékos == "v" else 8),
                                 szin=self.aktív_bábú.szin)

            if bástya:
                bástya.mozgot_e = True
                bástya.x = új_x
                bástya.y = (1 if self.aktiv_játékos == "v" else 8)

    def sakk(self):
        ellenség_király = keres_bábut(self.bábuk_lista, bábuk.Király, None, None, "s" if self.aktiv_játékos == "v" else "v")

        lépések = self.aktív_bábú.léphet(self.bábuk_lista)
        if f"{ellenség_király.x},{ellenség_király.y}" in [l.replace("+", "").replace("?", "") for l in lépések]:
            self.sakkban_van = True
            self.sakott_adó_bábú = self.aktív_bábú

    def sakba_van_e(self, király_szin, x, y, aktiv_bábu = None):
        """Visszaadja, hogy sakkban van-e a megadott színű király egy adott lépés után"""
        király = keres_bábut(self.bábuk_lista, bábuk.Király, szin=király_szin)
        if not király:
            return False

        # Másolat a tábláról és báburól
        bábuk_ideiglens_lista = copy.deepcopy(self.bábuk_lista)
        if aktiv_bábu == None:
            temp_babu = keres_bábut(bábuk_ideiglens_lista, 0, self.aktív_bábú.x, self.aktív_bábú.y, self.aktív_bábú.szin)
        else:
            temp_babu = keres_bábut(bábuk_ideiglens_lista, 0, aktiv_bábu.x, aktiv_bábu.y, aktiv_bábu.szin)

        # Ha lenne bábu ott, ahova lép, azt töröljük
        bábu_ott = keres_bábut(bábuk_ideiglens_lista, 0, x, y)
        if bábu_ott:
            bábuk_ideiglens_lista.remove(bábu_ott)

        temp_babu.x, temp_babu.y = x, y

        # Cél: Király pozícióját figyeljük
        cél_x = temp_babu.x if isinstance(temp_babu, bábuk.Király) else király.x
        cél_y = temp_babu.y if isinstance(temp_babu, bábuk.Király) else király.y
        cél = f"{cél_x},{cél_y}"

        return any(
            cél == mező.replace("+", "").replace("?", "")
            for babu in bábuk_ideiglens_lista
            if babu.szin != király_szin
            for mező in babu.léphet(bábuk_ideiglens_lista)
        )

    def matt_e(self, szin):
        for babu in self.bábuk_lista:
            if babu.szin != szin:
                continue

            lépések = babu.léphet(self.bábuk_lista)
            for lépés in lépések:
                x, y = map(int, lépés.replace("+", "").replace("?", "").split(','))

                if not self.sakba_van_e(szin, x, y, babu):  # Van olyan lépés, ami után nincs sakkban
                    return False

        return True  # Egyik lépés sem szüntette meg a sakkot → matt

    def patt_e(self, szin):
        saját_báuk_listálya = [babu for babu in self.bábuk_lista if babu.szin == szin]
        szabáylos_lépések = []
        for babu in saját_báuk_listálya:
            lépések = babu.léphet(self.bábuk_lista)
            for lépés in lépések:
                x, y = map(int, lépés.replace("+", "").replace("?", "").split(','))

                if not self.sakba_van_e(babu.szin, x, y, babu):  # Van olyan lépés, ami után nincs sakkban
                    szabáylos_lépések.append(lépés)
        if szabáylos_lépések:
            return False
        else:
            return True

    def állás_azonositó(self):
        azonosito = ""
        sánc = ""

        for bábu in self.bábuk_lista:
            if isinstance(bábu, bábuk.Király):
                lehetséges_mezök = bábu.léphet(self.bábuk_lista)
                for mező in lehetséges_mezök:
                    x, y = map(int, mező.replace("+", "").replace("?", "").split(','))
                    if "?" in mező:
                        if x == 3 and self.sáncolás_megjelenítés_feltétel(x, y, 3):
                            sánc += "OOO"
                        elif x == 7 and self.sáncolás_megjelenítés_feltétel(x, y, 7):
                            sánc += "OO"
            azonosito += f"{self.bábu_azonositó(type(bábu))}_{bábu.szin}:{self.betü(bábu.x)}{bábu.y},"
        return azonosito

    def bábu_azonositó(self, tipus):
        BÁBU_JELEK = {
            bábuk.Bástya: "B",
            bábuk.Huszár: "H",
            bábuk.Futó: "F",
            bábuk.Király: "K",
            bábuk.Vezér: "V",
            bábuk.Gyalog: "G",
        }

        return BÁBU_JELEK.get(tipus, "?")