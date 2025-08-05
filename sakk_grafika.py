
import tkinter as tk, tkinter.font as font
import tkinter.messagebox
from collections import defaultdict
import bábuk
import sakk_motor


class Alkalmazás(tk.Frame):
    világos_ikonok = {
        bábuk.Király: "♔",
        bábuk.Vezér: "♕",
        bábuk.Bástya: "♖",
        bábuk.Futó: "♗",
        bábuk.Huszár: "♘",
        bábuk.Gyalog: "♙",
    }
    sötét_ikonok = {
        bábuk.Király: "♚",
        bábuk.Vezér: "♛",
        bábuk.Bástya: "♜",
        bábuk.Futó: "♝",
        bábuk.Huszár: "♞",
        bábuk.Gyalog: "♟",
    }
    bábu_értékek = {
        bábuk.Gyalog: 1,
        bábuk.Huszár: 3,
        bábuk.Futó: 3,
        bábuk.Bástya: 5,
        bábuk.Vezér: 9,
        bábuk.Király: 0  # a király értékét nem számítjuk bele
    }

    def __init__(self, ablak):
        super().__init__(ablak)
        self.ablak = ablak
        self.ablak.resizable(False, False)
        self.pack()
        self.játék_indit()
        self.átalakulás_történik = False

    def sakk_tábla(self):
        if hasattr(self, "tábla"):
            self.tábla.destroy()
        if hasattr(self, "pálya"):
            self.pálya.destroy()
        self.kezdo_lap.destroy()
        self.pálya = tk.Frame(master=self.ablak)
        self.sötét_által_leütött_bábuk = tk.Frame(master=self.pálya)
        self.világos_által_leütött_bábuk = tk.Frame(master=self.pálya)
        for index, bábu_típus   in enumerate(self.világos_által_leütött_bábuk_listálya):
            ikon = self.sötét_ikonok.get(bábu_típus, "?")
            label = tk.Label(master=self.világos_által_leütött_bábuk, text=ikon)
            row = 1 if index % 2 == 0 else 0
            col = index // 2
            label.grid(row=row, column=col)
        for index, bábu_típus  in enumerate(self.sötét_által_leütött_bábuk_listálya):
            ikon = self.világos_ikonok.get(bábu_típus, "?")
            label = tk.Label(master=self.sötét_által_leütött_bábuk, text=ikon)
            row = 1 if index % 2 == 0 else 0
            col = index // 2
            label.grid(row=row, column=col)
        self.tábla = tk.Frame(master=self.pálya)
        for i, betű in enumerate("ABCDEFGH", start=2):
            tk.Label(master=self.tábla, text=betű).grid(row=9, column=i)

        for i in range(8):
            tk.Label(master=self.tábla, text=str(8 - i)).grid(row=i, column=1)
        self.mezők = [[tk.Button(self.tábla, width=4, height=1) for _ in range(8)] for _ in range(8)]
        for i in range(8):
            for j in range(8):

                gomb = self.mezők[i][j]
                gomb.config(command=lambda paraméter=f"{8 - i} {j + 1}": self.mező(paraméter),)
                gomb.config(bg="white" if (i + j) % 2 == 0 else "gray")
                gomb.grid(row=i, column=j + 2)
                self.gomb_felirat(i, j)

        self.sötét_által_leütött_bábuk.grid(row=0, column=0)
        self.tábla.grid(row=0, column=1)
        self.világos_által_leütött_bábuk.grid(row=0, column=2)
        #self.sötét_által_leütött_bábuk.pack(side="left")
        #self.tábla.pack(side="left")
        #self.világos_által_leütött_bábuk.pack(side="left")
        self.pálya.pack()

    def tábla_frissítés(self):
        if self.játék_vége:
            tk.messagebox.showinfo(title="játék vége",
                                   message="nyertél" if self.motor.aktiv_játékos == "s" else "vesztettél", )
            self.játék_indit()
            return
        for index, bábu_típus   in enumerate(self.világos_által_leütött_bábuk_listálya):
            ikon = self.sötét_ikonok.get(bábu_típus, "?")
            label = tk.Label(master=self.világos_által_leütött_bábuk, text=ikon)
            row = 1 if index % 2 == 0 else 0
            col = index // 2
            label.grid(row=row, column=col)
        for index, bábu_típus  in enumerate(self.sötét_által_leütött_bábuk_listálya):
            ikon = self.világos_ikonok.get(bábu_típus, "?")
            label = tk.Label(master=self.sötét_által_leütött_bábuk, text=ikon)
            row = 1 if index % 2 == 0 else 0
            col = index // 2
            label.grid(row=row, column=col)
        if hasattr(self, 'előny_hátrány'):
            self.elöny_hátrány.config(text="")
            self.elöny_hátrány.grid(row=2, column=1)
        if self.fehér_előnye > 0:
            self.előny_hátrány = tk.Label(master=self.világos_által_leütött_bábuk, text=self.fehér_előnye)
        elif self.fehér_előnye < 0:
            self.előny_hátrány = tk.Label(master=self.sötét_által_leütött_bábuk, text=abs(self.fehér_előnye))

        if hasattr(self, 'előny_hátrány'):
            self.előny_hátrány.grid(row=2, column=1)


        for i in range(8):
            for j in range(8):
                self.mezők[i][j].config(
                    bg="white" if (i + j) % 2 == 0 else "gray",
                    fg="black",  # <<< ez itt a lényeg!
                    text=""
                )
                self.gomb_felirat(i, j)

    def gomb_felirat(self, i, j):
        for babu in self.motor.bábuk_lista:
            if babu.x - 1 == j and babu.y == 8 - i:

                ikon = self.világos_ikonok.get(type(babu), "") if babu.szin == "v" else self.sötét_ikonok.get(type(babu), "")
                self.mezők[i][j].config(text=ikon)

    def beálitásokokat_megnyit(self):
        self.kezdo_lap.destroy()
        self.beálitások = tk.Frame(master=self.ablak)
        self.mégsem = tk.Button(
            self.beálitások,
            text="Mégsem",
            command=self.mégsem_gomb,
            height=3,
            width=50,
        )
        self.mégsem.pack()
        self.mentés = tk.Button(
            self.beálitások,
            text="Mentés",
            command=self.játék_indit,
            height=3,
            width=50,
        )
        self.mentés.pack()
        self.beálitások.pack()

    def mégsem_gomb(self):
        if tkinter.messagebox.askokcancel(
                "Megerősítés", "Biztos hogy nem akarod menteni a változásokat?"
        ):
            self.játék_indit()

    def betű(self, szám):
        return "ABCDEFGH"[szám - 1] if 1 <= szám <= 8 else "No access"

    def mező(self, ij):
        i, j = map(int, ij.split())

        if self.átalakulás_történik:
            self.átalakul()
        else:
            if not self.motor.bábu_lép:
                self.motor.bábu_lép = self.lehetséges_mezők_megjelenitése(i, j)
            else:
                döntetlen_kondíciók = self.motor.lépsés(i, j)

                if döntetlen_kondíciók == "háromszor ismételt állás":
                    tk.messagebox.showinfo(title="játék vége",
                                           message="döntetlen")
                    return

                if döntetlen_kondíciók == "ötven lépés szabály":
                    tk.messagebox.showinfo(title="játék vége",
                                           message="50 lépéses szabály alapján döntetlen")
                    return


                elif döntetlen_kondíciók == "patt":
                    tk.messagebox.showinfo(title="játék vége",
                                           message="döntetlen")
                    return

    def lehetséges_mezők_megjelenitése(self, i, j):
        self.motor.hova_léphet = ""
        for babu in self.motor.bábuk_lista:
            if babu.x == j and babu.y == i and babu.szin == self.motor.aktiv_játékos:
                self.motor.hova_léphet = babu.léphet(self.motor.bábuk_lista)
                self.motor.aktív_bábú = babu
                self.motor.bábu_lép = True
                break
        érvényes_lepések = []

        for item in self.motor.hova_léphet:
            x, y = map(int, item.replace("+", "").replace("?", "").split(','))
            ütés = "+" in item

            if self.motor.sakba_van_e(self.motor.aktiv_játékos, x, y):
                continue  # kihagyjuk, nem jelenítjük meg, és nem is lesz benne a végső listában

            if self.motor.sakkban_van:
                # csak a skot ado bábut leht leutni normálisan.
                if ütés:
                    self.mezők[8 - y][x - 1].config(background="green3", )
                else:
                    hol_lehet_blokkolni = self.motor.sakott_adó_bábú.léphet(self.motor.bábuk_lista)
                    if item in hol_lehet_blokkolni and (not isinstance(self.motor.aktív_bábú, bábuk.Király)):
                        self.mezők[8 - y][x - 1].config(text="•", fg="dark green")
                    elif item not in hol_lehet_blokkolni and (
                            isinstance(self.motor.aktív_bábú, bábuk.Király) and "?" not in item):
                        self.mezők[8 - y][x - 1].config(text="•", fg="dark green")
                    elif "?" in item:
                        continue

            elif "?" in item:
                if x == 3 and self.motor.sáncolás_megjelenítés_feltétel(x, y, 3):
                    self.mezők[8 - y][x - 1].config(text="•", fg="dark green")
                elif x == 7 and self.motor.sáncolás_megjelenítés_feltétel(x, y, 7):
                    self.mezők[8 - y][x - 1].config(text="•", fg="dark green")
                else:
                    continue

            else:
                if ütés:
                    self.mezők[8 - y][x - 1].config(background="green3", )
                else:
                    self.mezők[8 - y][x - 1].config(text="•", fg="dark green")
            érvényes_lepések.append(item)
        # Frissítsük az érvényes lépéseket a mezők alapján
        self.motor.hova_léphet = érvényes_lepések

        if not self.motor.hova_léphet:
            # tkinter.messagebox.showwarning("Figyelem", "Figyelem ezzel a báuval ne tudc lépni.")
            self.motor.aktív_bábú = None
            self.motor.bábu_lép = False
        return self.motor.bábu_lép

    def átalakul(self):
        """Kényszeríti az átalakulást, ha még nem történt meg."""
        for sor in self.mezők:
            for gomb in sor:
                gomb.config(state="disabled")
        if hasattr(self, "valaszto"):
            self.valaszto.destroy()

        self.választó = tk.Toplevel()
        self.választó.protocol("WM_DELETE_WINDOW", self.átalakul)  # Ha bezárja, újranyitja

        tk.Button(self.választó, text="♞",
                  command=lambda: self.motor.átalakulás("huszár")).grid()
        tk.Button(self.választó, text="♜",
                  command=lambda: self.motor.átalakulás("bástya")).grid()
        tk.Button(self.választó, text="♝",
                  command=lambda: self.motor.átalakulás("futó")).grid()
        tk.Button(self.választó, text="♛",
                  command=lambda: self.motor.átalakulás("vezér")).grid()

    def játék_indit(self):
        self.motor = sakk_motor.SakkMotor()
        if hasattr(self, "beálitások"):
            self.beálitások.destroy()
        if hasattr(self, "pálya"):
            self.pálya.destroy()
        self.fehér_előnye = 0
        self.játék_vége = False
        self.sötét_által_leütött_bábuk_listálya = []
        self.világos_által_leütött_bábuk_listálya = []
        self.lépés_számláló = 0
        self.állást_történelem = defaultdict(int)
        # Creating a Font object of "TkDefaultFont"
        self.alap_font = font.nametofont("TkDefaultFont")

        # Overriding default-font with custom settings
        # i.e changing font-family, size and weight
        self.alap_font.configure(family="Segoe Script", size=19, weight=font.BOLD)
        self.kezdo_lap = tk.Frame(master=self.ablak)
        self.új_játék = tk.Button(
            self.kezdo_lap,
            text="Új játék",
            command=self.sakk_tábla,
            height=3,
            width=50,
        )
        self.beálitások = tk.Button(
            self.kezdo_lap,
            text="Beállitások",
            command=self.beálitásokokat_megnyit,
            height=3,
            width=50,
        )
        self.új_játék.pack()
        self.beálitások.pack()
        self.kezdo_lap.pack()

Alkalmazás(tk.Tk()).mainloop()