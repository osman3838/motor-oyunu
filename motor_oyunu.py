import math
import os
import random
import sys

import pygame

pygame.init()

W, H = 500, 700
pencere = pygame.display.set_mode((W, H))
pygame.display.set_caption("Motor Oyunu ULTRA PRO")
saat = pygame.time.Clock()
ekran = pencere  # çizim hedefi (sarsıntı efekti için geçici değişir)

F_KUCUK = pygame.font.SysFont(None, 24)
F_ORTA = pygame.font.SysFont(None, 36)
F_BUYUK = pygame.font.SysFont(None, 72)

YOL_SOL, YOL_SAG = 50, W - 50
SERIT_SAYISI = 4
SERIT_GEN = (YOL_SAG - YOL_SOL) / SERIT_SAYISI
SKOR_DOSYASI = os.path.expanduser("~/.motor_oyunu_skor.txt")

MOTOR_GEN, MOTOR_YUK = 28, 76
MOTOR_Y = H - MOTOR_YUK - 25


def rekor_oku():
  try:
    with open(SKOR_DOSYASI) as f:
      return int(f.read().strip())
  except (OSError, ValueError):
    return 0


def rekor_yaz(v):
  try:
    with open(SKOR_DOSYASI, "w") as f:
      f.write(str(v))
  except OSError:
    pass


def yazi(metin, font, renk, merkez=None, sol=None, golge=True):
  y = font.render(metin, True, renk)
  r = y.get_rect()
  if merkez:
    r.center = merkez
  elif sol:
    r.topleft = sol
  if golge:
    g = font.render(metin, True, (0, 0, 0))
    ekran.blit(g, r.move(2, 2))
  ekran.blit(y, r)


class Parcacik:
  def __init__(self, x, y, vx, vy, omur, renk, boyut=3):
    self.x, self.y, self.vx, self.vy = x, y, vx, vy
    self.omur = self.maks = omur
    self.renk, self.boyut = renk, boyut

  def guncelle(self):
    self.x += self.vx
    self.y += self.vy
    self.omur -= 1

  def ciz(self):
    k = max(0, self.omur / self.maks)
    b = max(1, int(self.boyut * k))
    pygame.draw.circle(ekran, self.renk, (int(self.x), int(self.y)), b)


class Oyun:
  def __init__(self):
    self.rekor = rekor_oku()
    self.agaclar = [
        [random.choice([0, 1]), random.randint(0, H)] for _ in range(14)
    ]
    self.serit_y = 0.0
    self.sifirla()
    self.durum = "menu"

  def sifirla(self):
    self.durum = "menu"
    self.motor_x = W / 2 - MOTOR_GEN / 2
    self.can = 3
    self.mesafe = 0.0
    self.altin = 0
    self.hiz = 6.0
    self.nitro = 100.0
    self.nitro_aktif = False
    self.kalkan = 0
    self.yavas = 0
    self.dokunulmaz = 0
    self.titreme = 0
    self.engeller = []
    self.altinlar = []
    self.guclar = []
    self.parcaciklar = []
    self.engel_sayac = 40
    self.mesaj = ""
    self.mesaj_sure = 0
    self.baslangic = pygame.time.get_ticks()
    self.seviye = 1
    self.yeni_rekor = False

  # ---- yardımcılar ----
  @property
  def skor(self):
    return int(self.mesafe / 10) + self.altin * 10

  def mesaj_goster(self, m):
    self.mesaj, self.mesaj_sure = m, 90

  def serit_x(self, s, gen):
    return YOL_SOL + s * SERIT_GEN + (SERIT_GEN - gen) / 2

  def patlama(self, x, y, renkler, n=30):
    for _ in range(n):
      a = random.uniform(0, math.tau)
      v = random.uniform(1, 6)
      self.parcaciklar.append(
          Parcacik(x, y, math.cos(a) * v, math.sin(a) * v,
                   random.randint(20, 40), random.choice(renkler),
                   random.randint(3, 6)))

  @property
  def efektif_hiz(self):
    h = self.hiz * (0.5 if self.yavas > 0 else 1.0)
    if self.nitro_aktif:
      h *= 1.6
    return h

  # ---- spawn ----
  def spawn(self):
    self.engel_sayac -= 1
    if self.engel_sayac > 0:
      return
    aralik = max(22, 55 - self.seviye * 4)
    self.engel_sayac = random.randint(aralik // 2, aralik)
    # üst kısımda dolu şeritlerde doğma; en az 2 boş şerit kalsın
    dolu = {e["serit"] for e in self.engeller if e["y"] < 150}
    bos = [s for s in range(SERIT_SAYISI) if s not in dolu]
    if len(bos) < 2:
      return
    s = random.choice(bos)
    tur = random.choices(["koni", "araba", "bariyer"], [4, 4, 2])[0]
    if tur == "koni":
      gen, yuk, kayma = 34, 38, 0
    elif tur == "araba":
      gen, yuk, kayma = 38, 66, -random.uniform(0.2, 0.8)
    else:
      gen, yuk, kayma = 80, 26, 0
    self.engeller.append({
        "tur": tur, "serit": s, "gen": gen, "yuk": yuk,
        "x": self.serit_x(s, gen), "y": -yuk, "kayma": kayma,
        "renk": random.choice([(220, 50, 50), (60, 120, 220), (230, 200, 40),
                               (150, 70, 200)]),
    })
    if random.random() < 0.6:
      sa = random.choice([b for b in bos if b != s] or bos)
      for i in range(random.randint(2, 4)):
        self.altinlar.append(
            {"x": self.serit_x(sa, 18) + 9, "y": -60 - i * 40, "faz": i})
    if random.random() < 0.08:
      self.guclar.append({
          "tur": random.choice(["kalkan", "yavas", "can", "nitro"]),
          "x": self.serit_x(random.randrange(SERIT_SAYISI), 30) + 15,
          "y": -80})

  # ---- güncelle ----
  def guncelle(self, tuslar):
    hiz_x = 7
    sol = tuslar[pygame.K_LEFT] or tuslar[pygame.K_a]
    sag = tuslar[pygame.K_RIGHT] or tuslar[pygame.K_d]
    if sol and self.motor_x > YOL_SOL + 5:
      self.motor_x -= hiz_x
    if sag and self.motor_x < YOL_SAG - 5 - MOTOR_GEN:
      self.motor_x += hiz_x

    nitro_tus = tuslar[pygame.K_SPACE] or tuslar[pygame.K_UP]
    if nitro_tus and self.nitro > 0:
      self.nitro_aktif = True
      self.nitro = max(0, self.nitro - 0.9)
    else:
      self.nitro_aktif = False
      self.nitro = min(100, self.nitro + 0.15)

    eski_seviye = self.seviye
    self.seviye = 1 + int(self.mesafe // 2500)
    if self.seviye > eski_seviye:
      self.mesaj_goster(f"SEVIYE {self.seviye}!")
    self.hiz = min(14, 6 + (self.seviye - 1) * 0.9)
    v = self.efektif_hiz
    self.mesafe += v
    self.serit_y = (self.serit_y + v) % 80

    for a in self.agaclar:
      a[1] += v
      if a[1] > H + 40:
        a[1] = -40
        a[0] = random.choice([0, 1])

    self.spawn()
    for e in self.engeller:
      e["y"] += v + e["kayma"]
    for c in self.altinlar:
      c["y"] += v
      c["faz"] += 0.15
    for g in self.guclar:
      g["y"] += v
    self.engeller = [e for e in self.engeller if e["y"] < H + 80]
    self.altinlar = [c for c in self.altinlar if c["y"] < H + 20]
    self.guclar = [g for g in self.guclar if g["y"] < H + 20]

    # egzoz
    if random.random() < (0.9 if self.nitro_aktif else 0.4):
      renk = (80, 180, 255) if self.nitro_aktif else (150, 150, 150)
      self.parcaciklar.append(
          Parcacik(self.motor_x + 14 + random.uniform(-3, 3),
                   MOTOR_Y + MOTOR_YUK, random.uniform(-0.5, 0.5),
                   random.uniform(1, 3), 18, renk, 4))

    hit = pygame.Rect(self.motor_x + 4, MOTOR_Y + 4, MOTOR_GEN - 8,
                      MOTOR_YUK - 8)

    for c in self.altinlar[:]:
      if hit.inflate(10, 10).colliderect(
          pygame.Rect(c["x"] - 9, c["y"] - 9, 18, 18)):
        self.altinlar.remove(c)
        self.altin += 1
        self.patlama(c["x"], c["y"], [(255, 215, 0), (255, 245, 150)], 8)
    for g in self.guclar[:]:
      if hit.inflate(14, 14).colliderect(
          pygame.Rect(g["x"] - 15, g["y"] - 15, 30, 30)):
        self.guclar.remove(g)
        if g["tur"] == "kalkan":
          self.kalkan = 600
          self.mesaj_goster("KALKAN!")
        elif g["tur"] == "yavas":
          self.yavas = 420
          self.mesaj_goster("YAVAŞ ZAMAN!")
        elif g["tur"] == "can":
          self.can = min(5, self.can + 1)
          self.mesaj_goster("+1 CAN")
        else:
          self.nitro = 100
          self.mesaj_goster("NITRO DOLU!")
        self.patlama(g["x"], g["y"], [(255, 255, 255), (120, 220, 255)], 20)

    if self.dokunulmaz > 0:
      self.dokunulmaz -= 1
    else:
      for e in self.engeller:
        if hit.colliderect(pygame.Rect(e["x"], e["y"], e["gen"], e["yuk"])):
          self.engeller.remove(e)
          self.patlama(e["x"] + e["gen"] / 2, e["y"] + e["yuk"] / 2,
                       [(255, 120, 0), (255, 220, 0), (200, 200, 200)], 40)
          if self.kalkan > 0:
            self.kalkan = 0
            self.mesaj_goster("KALKAN KIRILDI")
          else:
            self.can -= 1
            self.titreme = 18
            self.dokunulmaz = 90
          break

    for p in self.parcaciklar:
      p.guncelle()
    self.parcaciklar = [p for p in self.parcaciklar if p.omur > 0]
    self.kalkan = max(0, self.kalkan - 1)
    self.yavas = max(0, self.yavas - 1)
    self.titreme = max(0, self.titreme - 1)
    self.mesaj_sure = max(0, self.mesaj_sure - 1)

    if self.can <= 0:
      self.durum = "bitti"
      self.yeni_rekor = self.skor > self.rekor
      if self.yeni_rekor:
        self.rekor = self.skor
        rekor_yaz(self.rekor)

  # ---- çizim ----
  def gece_orani(self):
    return (math.sin(self.mesafe / 3000.0 - 1.2) + 1) / 2 * 0.65

  def ciz_arkaplan(self):
    ekran.fill((34, 139, 34))
    for tur, y in self.agaclar:
      for x in (18, W - 18):
        pygame.draw.rect(ekran, (90, 55, 25), (x - 3, y, 6, 14))
        pygame.draw.circle(ekran, (20, 100, 30) if tur else (30, 120, 40),
                           (x, int(y)), 14)
    pygame.draw.rect(ekran, (45, 45, 48), (YOL_SOL, 0, YOL_SAG - YOL_SOL, H))
    pygame.draw.rect(ekran, (230, 230, 230), (YOL_SOL, 0, 6, H))
    pygame.draw.rect(ekran, (230, 230, 230), (YOL_SAG - 6, 0, 6, H))
    for i in range(1, SERIT_SAYISI):
      x = int(YOL_SOL + i * SERIT_GEN)
      for y in range(-80, H, 80):
        pygame.draw.rect(ekran, (200, 200, 200),
                         (x - 3, y + self.serit_y, 6, 36))

  def ciz_motor(self, x, y):
    x, y = int(x), int(y)
    if self.dokunulmaz > 0 and (self.dokunulmaz // 5) % 2 == 0:
      return
    pygame.draw.rect(ekran, (15, 15, 15), (x + 8, y, 12, 18), border_radius=4)
    pygame.draw.rect(ekran, (15, 15, 15), (x + 7, y + 56, 14, 20),
                     border_radius=4)
    pygame.draw.rect(ekran, (255, 140, 0), (x + 5, y + 14, 18, 46),
                     border_radius=6)
    pygame.draw.rect(ekran, (210, 210, 210), (x, y + 20, 28, 5),
                     border_radius=2)
    pygame.draw.circle(ekran, (255, 255, 255), (x + 14, y + 38), 8)
    if self.kalkan > 0:
      t = pygame.time.get_ticks() / 150
      r = 44 + int(math.sin(t) * 2)
      s = pygame.Surface((r * 2, r * 2), pygame.SRCALPHA)
      pygame.draw.circle(s, (80, 170, 255, 70), (r, r), r)
      pygame.draw.circle(s, (160, 220, 255, 200), (r, r), r, 3)
      ekran.blit(s, (x + 14 - r, y + 38 - r))

  def ciz_engel(self, e):
    x, y, g, h = int(e["x"]), int(e["y"]), e["gen"], e["yuk"]
    if e["tur"] == "koni":
      pygame.draw.polygon(ekran, (255, 110, 0),
                          [(x + g // 2, y), (x + g, y + h), (x, y + h)])
      pygame.draw.rect(ekran, (255, 255, 255), (x + 8, y + h // 2, g - 16, 6))
    elif e["tur"] == "araba":
      pygame.draw.rect(ekran, e["renk"], (x, y, g, h), border_radius=9)
      pygame.draw.rect(ekran, (30, 30, 40), (x + 5, y + 14, g - 10, 18),
                       border_radius=4)
      pygame.draw.rect(ekran, (255, 255, 200), (x + 3, y + h - 8, 8, 5))
      pygame.draw.rect(ekran, (255, 255, 200), (x + g - 11, y + h - 8, 8, 5))
    else:
      pygame.draw.rect(ekran, (240, 240, 240), (x, y, g, h), border_radius=4)
      for i in range(0, g - 10, 20):
        pygame.draw.polygon(ekran, (220, 40, 40),
                            [(x + i, y + h), (x + i + 10, y),
                             (x + i + 20, y), (x + i + 10, y + h)])

  def ciz_gece(self):
    o = self.gece_orani()
    if o < 0.03:
      return
    karanlik = pygame.Surface((W, H), pygame.SRCALPHA)
    karanlik.fill((0, 0, 30, int(o * 255)))
    cx = int(self.motor_x + MOTOR_GEN / 2)
    pygame.draw.polygon(karanlik, (0, 0, 0, 0),
                        [(cx - 10, MOTOR_Y + 10), (cx + 10, MOTOR_Y + 10),
                         (cx + 90, MOTOR_Y - 280), (cx - 90, MOTOR_Y - 280)])
    ekran.blit(karanlik, (0, 0))

  def ciz_hud(self):
    yazi(f"Skor: {self.skor}", F_ORTA, (255, 255, 255), sol=(62, 12))
    yazi(f"Rekor: {self.rekor}", F_KUCUK, (255, 230, 120), sol=(62, 44))
    yazi(f"Seviye {self.seviye}", F_KUCUK, (255, 255, 255), sol=(62, 66))
    yazi(f"Altın: {self.altin}", F_KUCUK, (255, 215, 0), sol=(62, 86))
    for i in range(self.can):
      cx = W - 70 - i * 26
      pygame.draw.circle(ekran, (230, 40, 70), (cx - 5, 28), 7)
      pygame.draw.circle(ekran, (230, 40, 70), (cx + 5, 28), 7)
      pygame.draw.polygon(ekran, (230, 40, 70),
                          [(cx - 12, 31), (cx + 12, 31), (cx, 46)])
    pygame.draw.rect(ekran, (20, 20, 20), (W - 150, 62, 100, 12))
    renk = (80, 180, 255) if self.nitro_aktif else (40, 120, 220)
    pygame.draw.rect(ekran, renk, (W - 150, 62, int(self.nitro), 12))
    pygame.draw.rect(ekran, (255, 255, 255), (W - 150, 62, 100, 12), 1)
    yazi("NITRO", F_KUCUK, (255, 255, 255), sol=(W - 150, 78))
    if self.kalkan > 0:
      yazi(f"Kalkan {self.kalkan // 60 + 1}s", F_KUCUK, (140, 210, 255),
           sol=(62, 106))
    if self.yavas > 0:
      yazi(f"Yavaş {self.yavas // 60 + 1}s", F_KUCUK, (200, 150, 255),
           sol=(62, 126))
    if self.mesaj_sure > 0:
      yazi(self.mesaj, F_ORTA, (255, 255, 255), merkez=(W // 2, 180))

  def ciz_guc(self, g):
    x, y = int(g["x"]), int(g["y"])
    renk, harf = {
        "kalkan": ((80, 170, 255), "K"), "yavas": ((170, 110, 240), "Y"),
        "can": ((230, 50, 80), "+"), "nitro": ((60, 200, 255), "N"),
    }[g["tur"]]
    pygame.draw.circle(ekran, renk, (x, y), 15)
    pygame.draw.circle(ekran, (255, 255, 255), (x, y), 15, 2)
    yazi(harf, F_KUCUK, (255, 255, 255), merkez=(x, y), golge=False)

  def ciz(self):
    global ekran
    ox = random.randint(-4, 4) if self.titreme else 0
    oy = random.randint(-4, 4) if self.titreme else 0
    ekran = pygame.Surface((W, H))
    self.ciz_arkaplan()
    for c in self.altinlar:
      gen = max(3, int(abs(math.cos(c["faz"])) * 9))
      pygame.draw.ellipse(ekran, (255, 200, 0),
                          (c["x"] - gen, c["y"] - 9, gen * 2, 18))
      pygame.draw.ellipse(ekran, (255, 240, 120),
                          (c["x"] - gen, c["y"] - 9, gen * 2, 18), 2)
    for g in self.guclar:
      self.ciz_guc(g)
    for e in self.engeller:
      self.ciz_engel(e)
    if self.durum != "menu":
      self.ciz_motor(self.motor_x, MOTOR_Y)
    for p in self.parcaciklar:
      p.ciz()
    self.ciz_gece()
    if self.nitro_aktif:
      for _ in range(6):
        x = random.choice([random.randint(YOL_SOL, YOL_SOL + 25),
                           random.randint(YOL_SAG - 25, YOL_SAG)])
        y = random.randint(0, H)
        pygame.draw.line(ekran, (200, 230, 255), (x, y), (x, y + 30), 1)
    if self.durum != "menu":
      self.ciz_hud()
    self.ciz_ekranlar()
    sahne = ekran
    ekran = pencere
    pencere.fill((0, 0, 0))
    pencere.blit(sahne, (ox, oy))

  def ciz_ekranlar(self):
    if self.durum == "menu":
      yazi("MOTOR OYUNU", F_BUYUK, (255, 140, 0), merkez=(W // 2, 190))
      yazi("ULTRA PRO", F_ORTA, (255, 255, 255), merkez=(W // 2, 245))
      yazi("ENTER: Başla", F_ORTA, (255, 255, 255), merkez=(W // 2, 340))
      yazi("Ok tuşları / A-D: Yönlendir", F_KUCUK, (230, 230, 230),
           merkez=(W // 2, 400))
      yazi("BOŞLUK / Yukarı: Nitro", F_KUCUK, (230, 230, 230),
           merkez=(W // 2, 425))
      yazi("P: Duraklat    ESC: Çıkış", F_KUCUK, (230, 230, 230),
           merkez=(W // 2, 450))
      yazi("K=Kalkan  Y=Yavaş zaman  +=Can  N=Nitro", F_KUCUK, (255, 215, 0),
           merkez=(W // 2, 495))
      yazi(f"Rekor: {self.rekor}", F_ORTA, (255, 230, 120),
           merkez=(W // 2, 560))
    elif self.durum == "geri":
      kalan = 3 - (pygame.time.get_ticks() - self.baslangic) // 1000
      yazi(str(max(1, kalan)), F_BUYUK, (255, 255, 255),
           merkez=(W // 2, H // 2))
    elif self.durum == "dur":
      yazi("DURAKLATILDI", F_BUYUK, (255, 255, 255), merkez=(W // 2, 300))
      yazi("P: Devam", F_ORTA, (255, 255, 255), merkez=(W // 2, 360))
    elif self.durum == "bitti":
      kar = pygame.Surface((W, H), pygame.SRCALPHA)
      kar.fill((0, 0, 0, 150))
      ekran.blit(kar, (0, 0))
      yazi("OYUN BİTTİ", F_BUYUK, (255, 80, 80), merkez=(W // 2, 230))
      yazi(f"Skor: {self.skor}", F_ORTA, (255, 255, 255),
           merkez=(W // 2, 310))
      yazi(f"Altın: {self.altin}   Seviye: {self.seviye}", F_KUCUK,
           (255, 215, 0), merkez=(W // 2, 345))
      if self.yeni_rekor:
        yazi("YENİ REKOR!", F_ORTA, (255, 230, 0), merkez=(W // 2, 390))
      else:
        yazi(f"Rekor: {self.rekor}", F_ORTA, (255, 230, 120),
             merkez=(W // 2, 390))
      yazi("R: Tekrar    M: Menü", F_ORTA, (255, 255, 255),
           merkez=(W // 2, 460))


def main():
  o = Oyun()
  while True:
    for olay in pygame.event.get():
      if olay.type == pygame.QUIT:
        pygame.quit()
        sys.exit()
      if olay.type == pygame.KEYDOWN:
        k = olay.key
        if k == pygame.K_ESCAPE:
          pygame.quit()
          sys.exit()
        if o.durum == "menu" and k in (pygame.K_RETURN, pygame.K_SPACE):
          o.sifirla()
          o.durum = "geri"
        elif o.durum == "bitti" and k == pygame.K_r:
          o.sifirla()
          o.durum = "geri"
        elif o.durum == "bitti" and k == pygame.K_m:
          o.sifirla()
        elif k == pygame.K_p and o.durum == "oyun":
          o.durum = "dur"
        elif k == pygame.K_p and o.durum == "dur":
          o.durum = "oyun"

    if o.durum == "geri":
      if pygame.time.get_ticks() - o.baslangic >= 3000:
        o.durum = "oyun"
    elif o.durum == "oyun":
      o.guncelle(pygame.key.get_pressed())
    elif o.durum == "menu":
      o.serit_y = (o.serit_y + 3) % 80
      for a in o.agaclar:
        a[1] += 3
        if a[1] > H + 40:
          a[1] = -40

    o.ciz()
    pygame.display.flip()
    saat.tick(60)


if __name__ == "__main__":
  main()
