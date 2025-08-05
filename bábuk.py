from abc import ABC, abstractmethod
from math import gamma

class Bábu(ABC):
    def __init__(self, x, y, szin):
        self.x = x
        self.y = y
        self.szin = szin

    @abstractmethod
    def léphet(self):
        pass

    @abstractmethod
    def mozog(self):
        pass

    # @abstractmethod
    # def üt(self):
    # pass

class Király(Bábu):
    def __init__(self, x, y, szin):
        self.sáncolhat_e = True
        super(Király, self).__init__(x, y, szin)

    def léphet(self, más_bábuk):
        lehtséges_mezök = [
            f"{self.x-1},{self.y+1}",
            f"{self.x},{self.y+1}",
            f"{self.x+1},{self.y+1}",
            f"{self.x-1},{self.y}",
            f"{self.x+1},{self.y}",
            f"{self.x-1},{self.y-1}",
            f"{self.x},{self.y-1}",
            f"{self.x+1},{self.y-1}",
        ]
        lehtséges_mezök = [
            mező
            for mező in lehtséges_mezök
            if 1 <= int(mező.split(",")[0]) <= 8 and 1 <= int(mező.split(",")[1]) <= 8
        ]

        új_lehetőségek = []

        for mező in lehtséges_mezök:
            x, y = map(int, mező.split(','))  # Szétszedjük az X, Y koordinátákat

            # Megnézzük, hogy van-e itt bábu
            bábu_ott = next((babu for babu in más_bábuk if babu.x == x and babu.y == y), None)

            if bábu_ott:  # Ha van bábu ott
                if bábu_ott.szin == self.szin:
                    continue  # Ha saját bábu, kihagyjuk
                else:
                    új_lehetőségek.append(f"{x},{y}+")  # Ha ellenfél, jelezzük "+"-al
            else:
                új_lehetőségek.append(mező)  # Ha üres, simán hozzáadjuk
                if self.sáncolhat_e:
                    if all(not (babu.x == x and babu.y == self.y) for x in [self.x + 1, self.x + 2] for babu in
                           más_bábuk):
                        új_lehetőségek.append(f"{self.x + 2},{self.y}?")
                    if all(not (babu.x == x and babu.y == self.y) for x in [self.x - 1, self.x - 2, self.x - 3] for babu in
                           más_bábuk):
                        új_lehetőségek.append(f"{self.x - 2},{self.y}?")
        return új_lehetőségek

    def mozog(self, x, y):
        self.x = x
        self.y = y
        self.sáncolhat_e = False

class Gyalog(Bábu):
    def __init__(self, x, y, szin):
        self.en_passant = False
        super(Gyalog, self).__init__(x, y, szin)

    def léphet(self, más_bábuk):
        lehtséges_mezök = [
            f"{self.x-1},{self.y+1}",
            f"{self.x},{self.y+1}",
            f"{self.x+1},{self.y+1}",
            f"{self.x-1},{self.y-1}",
            f"{self.x},{self.y-1}",
            f"{self.x+1},{self.y-1}",
        ]
        irány = 1 if self.szin == 'v' else -1  # Fehér (v) felfelé, fekete (s) lefelé lép
        bábu_elötte = next((babu for babu in más_bábuk if babu.x == self.x and babu.y == self.y + irány), None)

        lehtséges_mezök = [
            mező for mező in lehtséges_mezök
            if 1 <= int(mező.split(",")[0]) <= 8 and 1 <= int(mező.split(",")[1]) <= 8 and (
                self.y < int(mező.split(",")[1]) if self.szin == 'v' else self.y > int(mező.split(",")[1]))
        ]

        if self.y == (2 if self.szin == 'v' else 7) and bábu_elötte is None:
            lehtséges_mezök.append(f"{self.x},{self.y + 2 * irány}")


        új_lehetőségek = []

        for mező in lehtséges_mezök:
            x, y = map(int, mező.split(','))  # Szétszedjük az X, Y koordinátákat

            # Megnézzük, hogy van-e itt bábu
            bábu_ott = next((babu for babu in más_bábuk if babu.x == x and babu.y == y), None)

            if bábu_ott:  # Ha van bábu ott
                if bábu_ott.szin == self.szin:
                    continue  # Ha saját bábu, kihagyjuk
                elif self.x != x:
                    új_lehetőségek.append(f"{x},{y}+")  # Ha ellenfél, jelezzük "+"-al
            elif self.x == x:
                új_lehetőségek.append(mező)  # Ha üres, simán hozzáadjuk

        for babu in más_bábuk:
            if isinstance(babu, Gyalog) and babu.en_passant:  # Csak gyalogokra és en passant-ra figyelünk
                if babu.szin != self.szin and abs(babu.x - self.x) == 1 and babu.y == self.y:
                    új_lehetőségek.append(f"{babu.x},{self.y + 1}+") if self.szin == "v" else új_lehetőségek.append(
                        f"{babu.x},{self.y - 1}+")

        return új_lehetőségek

    def mozog(self, x, y):
        if abs(self.y - y) == 2:  # Ha két mezőt lépett előre
            self.en_passant = True
        else:
            self.en_passant = False
        self.x = x
        self.y = y

class Huszár(Bábu):
    def léphet(self, más_bábuk):
        lehtséges_mezök = [
            f"{self.x+2},{self.y+1}",
            f"{self.x+2},{self.y-1}",
            f"{self.x-2},{self.y+1}",
            f"{self.x-2},{self.y-1}",
            f"{self.x-1},{self.y+2}",
            f"{self.x-1},{self.y-2}",
            f"{self.x+1},{self.y-2}",
            f"{self.x+1},{self.y+2}",
        ]
        lehtséges_mezök = [
            mező
            for mező in lehtséges_mezök
            if 1 <= int(mező.split(",")[0]) <= 8 and 1 <= int(mező.split(",")[1]) <= 8
        ]
        új_lehetőségek = []

        for mező in lehtséges_mezök:
            x, y = map(int, mező.split(','))  # Szétszedjük az X, Y koordinátákat

            # Megnézzük, hogy van-e itt bábu
            bábu_ott = next((babu for babu in más_bábuk if babu.x == x and babu.y == y), None)

            if bábu_ott:  # Ha van bábu ott
                if bábu_ott.szin == self.szin:
                    continue  # Ha saját bábu, kihagyjuk
                else:
                    új_lehetőségek.append(f"{x},{y}+")  # Ha ellenfél, jelezzük "+"-al
            else:
                új_lehetőségek.append(mező)  # Ha üres, simán hozzáadjuk
        return új_lehetőségek

    def mozog(self, x, y):
        self.x = x
        self.y = y

class Bástya(Bábu):
    def __init__(self, x, y, szin):
        self.mozgot_e = False
        super(Bástya, self).__init__(x, y, szin)

    def léphet(self, más_bábuk):
        lehetséges_mezők = []

        # 4 irány: Felfelé, Lefelé, Balra, Jobbra
        irányok = [(0, 1), (0, -1), (-1, 0), (1, 0)]

        for dx, dy in irányok:
            x, y = self.x, self.y
            while True:
                x += dx
                y += dy

                # Ha a bástya kilépne a tábla határain kívülre, kilépünk az adott irányból
                if not (1 <= x <= 8 and 1 <= y <= 8):
                    break

                # Ellenőrizzük, hogy van-e bábu ezen a mezőn
                bábu_ott = next((babu for babu in más_bábuk if babu.x == x and babu.y == y), None)

                if bábu_ott:
                    # Ha az ellenfél bábuját találja, még ezt a lépést engedjük és jelezzük ütési lehetőségként
                    if bábu_ott.szin != self.szin:
                        lehetséges_mezők.append(f"{x},{y}+")
                    break  # Saját bábu vagy ellenség megállítja a mozgást

                # Ha nincs bábu, simán hozzáadjuk a lehetséges lépésekhez
                lehetséges_mezők.append(f"{x},{y}")

        return lehetséges_mezők

    def mozog(self, x, y):
        self.x = x
        self.y = y
        self.mozgot_e = True

class Futó(Bábu):
    def léphet(self, más_bábuk):
        lehetséges_mezők = []

        # 4 irány: jobb fel, bal fel, jobb le, bal le
        irányok = [(1, 1), (-1, 1), (1, -1), (-1, -1),]

        for dx, dy in irányok:
            x, y = self.x, self.y
            while True:
                x += dx
                y += dy

                # Ha a bástya kilépne a tábla határain kívülre, kilépünk az adott irányból
                if not (1 <= x <= 8 and 1 <= y <= 8):
                    break

                # Ellenőrizzük, hogy van-e bábu ezen a mezőn
                bábu_ott = next((babu for babu in más_bábuk if babu.x == x and babu.y == y), None)

                if bábu_ott:
                    # Ha az ellenfél bábuját találja, még ezt a lépést engedjük és jelezzük ütési lehetőségként
                    if bábu_ott.szin != self.szin:
                        lehetséges_mezők.append(f"{x},{y}+")
                    break  # Saját bábu vagy ellenség megállítja a mozgást

                # Ha nincs bábu, simán hozzáadjuk a lehetséges lépésekhez
                lehetséges_mezők.append(f"{x},{y}")

        return lehetséges_mezők

    def mozog(self, x, y):
            self.x = x
            self.y = y

class Vezér(Bábu):
    def léphet(self, más_bábuk):
        lehetséges_mezők = []

        # 8 irány: Felfelé, Jobb fel, Jobbra, jobb le, Lefelé,  Bal le    Balra,   Bal fel
        irányok = [(0, 1),  (1, 1),   (1, 0), (1, -1), (0, -1), (-1, -1), (-1, 0), (-1, 1), ]

        for dx, dy in irányok:
            x, y = self.x, self.y
            while True:
                x += dx
                y += dy

                # Ha a bástya kilépne a tábla határain kívülre, kilépünk az adott irányból
                if not (1 <= x <= 8 and 1 <= y <= 8):
                    break

                # Ellenőrizzük, hogy van-e bábu ezen a mezőn
                bábu_ott = next((babu for babu in más_bábuk if babu.x == x and babu.y == y), None)

                if bábu_ott:
                    # Ha az ellenfél bábuját találja, még ezt a lépést engedjük és jelezzük ütési lehetőségként
                    if bábu_ott.szin != self.szin:
                        lehetséges_mezők.append(f"{x},{y}+")
                    break  # Saját bábu vagy ellenség megállítja a mozgást

                # Ha nincs bábu, simán hozzáadjuk a lehetséges lépésekhez
                lehetséges_mezők.append(f"{x},{y}")

        return lehetséges_mezők

    def mozog(self, x, y):
            self.x = x
            self.y = y