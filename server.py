import pygame  # pyright: ignore[reportMissingImports]

# PENCERE
pygame.init()
clock = pygame.time.Clock()
genislik = 600
yukseklik = 800
pencere = pygame.display.set_mode((genislik, yukseklik))
pygame.display.set_caption("Motor Oyunu :)")

#YOL
yol = pygame.image.load("yol.png")


# OYUN DÖNGÜSÜ
oyun = True
while oyun:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            Oyun = False

    #EKRANI GÜNCELLE
    pencere.blit(yol,(0,0))

    clock.tick(60)
    pygame.display.update()

pygame.quit()