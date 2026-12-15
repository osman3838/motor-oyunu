import random
import sys
import pygame

pygame.init()

GENISLIK, YUKSEKLIK = 500, 700
ekran = pygame.display.set_mode((GENISLIK, YUKSEKLIK))
pygame.display.set_caption("Motor Oyunu")
saat = pygame.time.Clock()

# Motosiklet ayarları (daha dar ve kıvrak)
motor_gen, motor_yuk = 28, 76
motor_x = GENISLIK // 2 - motor_gen // 2
motor_y = YUKSEKLIK - motor_yuk - 25
motor_hiz = 7

# Engel (trafik dubası / bariyer) ayarları
engel_gen, engel_yuk = 44, 44
engel_x = random.randint(60, GENISLIK - 60 - engel_gen)
engel_y = -engel_yuk
engel_hiz = 6

# Yol şerit animasyonu
serit_y = 0
skor = 0
yazi_tipi = pygame.font.SysFont(None, 36)


def motor_ciz(yuzey, x, y):
  # Tekerlekler
  pygame.draw.rect(
      yuzey, (15, 15, 15), (x + 8, y, 12, 18), border_radius=4
  )  # Ön teker
  pygame.draw.rect(
      yuzey, (15, 15, 15), (x + 7, y + 56, 14, 20), border_radius=4
  )  # Arka teker
  # Gövde
  pygame.draw.rect(
      yuzey, (255, 140, 0), (x + 5, y + 14, 18, 46), border_radius=6
  )
  # Gidon
  pygame.draw.rect(yuzey, (210, 210, 210), (x, y + 20, 28, 5), border_radius=2)
  # Kask (sürücü)
  pygame.draw.circle(yuzey, (255, 255, 255), (x + 14, y + 38), 8)


def sifirla():
  global motor_x, engel_x, engel_y, engel_hiz, serit_y, skor, oyun_bitti, baslangic
  motor_x = GENISLIK // 2 - motor_gen // 2
  engel_x = random.randint(60, GENISLIK - 60 - engel_gen)
  engel_y = -engel_yuk
  engel_hiz = 6
  serit_y = 0
  skor = 0
  oyun_bitti = False
  baslangic = pygame.time.get_ticks()


buyuk_yazi = pygame.font.SysFont(None, 64)
oyun_bitti = False
baslangic = pygame.time.get_ticks()

while True:
  for olay in pygame.event.get():
    if olay.type == pygame.QUIT:
      pygame.quit()
      sys.exit()
    if olay.type == pygame.KEYDOWN and olay.key == pygame.K_r and oyun_bitti:
      sifirla()

  kalan = 3 - (pygame.time.get_ticks() - baslangic) // 1000
  if kalan > 0 and not oyun_bitti:
    ekran.fill((34, 139, 34))
    pygame.draw.rect(ekran, (45, 45, 48), (50, 0, GENISLIK - 100, YUKSEKLIK))
    motor_ciz(ekran, motor_x, motor_y)
    y = buyuk_yazi.render(str(kalan), True, (255, 255, 255))
    ekran.blit(y, y.get_rect(center=(GENISLIK // 2, YUKSEKLIK // 2)))
    pygame.display.flip()
    saat.tick(60)
    continue

  if oyun_bitti:
    a = buyuk_yazi.render("Oyun bitti", True, (255, 255, 255))
    b = yazi_tipi.render(f"Skor: {skor}  -  R: yeniden başla", True, (255, 255, 255))
    ekran.blit(a, a.get_rect(center=(GENISLIK // 2, YUKSEKLIK // 2 - 20)))
    ekran.blit(b, b.get_rect(center=(GENISLIK // 2, YUKSEKLIK // 2 + 30)))
    pygame.display.flip()
    saat.tick(30)
    continue

  # Yön tuşları ile kontrol
  tuslar = pygame.key.get_pressed()
  if tuslar[pygame.K_LEFT] and motor_x > 55:
    motor_x -= motor_hiz
  if tuslar[pygame.K_RIGHT] and motor_x < GENISLIK - 55 - motor_gen:
    motor_x += motor_hiz

  # Yol şeritleri ve engel hareketi
  serit_y = (serit_y + engel_hiz) % 80
  engel_y += engel_hiz
  if engel_y > YUKSEKLIK:
    engel_y = -engel_yuk
    engel_x = random.randint(60, GENISLIK - 60 - engel_gen)
    skor += 1
    engel_hiz = min(15, 6 + skor * 0.35)

  # Çarpışma kontrolü
  motor_rect = pygame.Rect(motor_x + 4, motor_y + 4, motor_gen - 8, motor_yuk - 8)
  engel_rect = pygame.Rect(engel_x, engel_y, engel_gen, engel_yuk)
  if motor_rect.colliderect(engel_rect):
    oyun_bitti = True

  # Çizimler
  ekran.fill((34, 139, 34))  # Yol kenarı çimen
  pygame.draw.rect(ekran, (45, 45, 48), (50, 0, GENISLIK - 100, YUKSEKLIK))  # Asfalt
  pygame.draw.rect(ekran, (230, 230, 230), (50, 0, 6, YUKSEKLIK))  # Sol çizgi
  pygame.draw.rect(ekran, (230, 230, 230), (GENISLIK - 56, 0, 6, YUKSEKLIK))  # Sağ çizgi

  # Kesikli orta şerit
  for y in range(-80, YUKSEKLIK, 80):
    pygame.draw.rect(ekran, (240, 240, 240), (GENISLIK // 2 - 4, y + serit_y, 8, 40))

  motor_ciz(ekran, motor_x, motor_y)
  pygame.draw.rect(ekran, (220, 50, 50), engel_rect, border_radius=8)

  skor_yazi = yazi_tipi.render(f"Skor: {skor}", True, (255, 255, 255))
  ekran.blit(skor_yazi, (65, 15))

  pygame.display.flip()
  saat.tick(60)