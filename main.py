import pygame
import sys
import random

pygame.init()
pygame.mixer.init()

# ---------------- Configurações ----------------
LARGURA = 800
ALTURA = 600
tela = pygame.display.set_mode((LARGURA, ALTURA))
pygame.display.set_caption("Demo Jogo 2D - Fada")

AMARELO = (255, 215, 0)

# ---------------- Recursos ----------------
bg_img = pygame.image.load("assets/background.jpg")
MUNDO_LARGURA = 4000
bg_img = pygame.transform.scale(bg_img, (MUNDO_LARGURA, ALTURA))

player_img = pygame.image.load("assets/player_img.png")
player_img = pygame.transform.scale(player_img, (110, 110))

coin_img = pygame.image.load("assets/coin.png")
coin_img = pygame.transform.scale(coin_img, (40, 40))

obstacle_img = pygame.image.load("assets/obstacle.png")
obstacle_img = pygame.transform.scale(obstacle_img, (50, 50))

portal_img = pygame.Surface((80, 80))
portal_img.fill(AMARELO)

# ---------- Fonte retrô ----------
def fonte_retro(size):
    nomes = ["pressstart2p", "arcade", "pixel", "retro", "monospace"]
    for n in nomes:
        path = pygame.font.match_font(n)
        if path:
            return pygame.font.Font(path, size)
    return pygame.font.Font(None, size)

font        = pygame.font.Font(None, 36)
win_font    = pygame.font.Font(None, 72)
retro_small = fonte_retro(28)     # menor

# ---------- Sons ----------
som_tela_inicial = pygame.mixer.Sound("assets/sounds/menu.mp3")
som_jogo_fundo   = pygame.mixer.Sound("assets/sounds/jogo.mp3")
som_coin         = pygame.mixer.Sound("assets/sounds/coin.wav")
som_monstro      = pygame.mixer.Sound("assets/sounds/monster.wav")

som_tela_inicial.play(-1)  # loop infinito na tela inicial

# ---------- Estados ----------
TELA_INICIAL = 0
TELA_HISTORIA = 1
TELA_INSTRUCOES = 2
JOGANDO = 3
TELA_VITORIA = 4
estado = TELA_INICIAL

# ---------- Funções ----------
def criar_moedas():
    c = []
    for g in range(10):
        base_x = 200 + g * 350
        base_y = ALTURA // 2 + random.randint(-100, 100)
        for i in range(3):
            c.append({"x": base_x + i * 50,
                      "y": base_y + random.randint(-20, 20),
                      "collected": False})
    return c

def criar_monstros():
    o = []
    for _ in range(15):
        o.append({
            "x": random.randint(200, MUNDO_LARGURA - 100),
            "y": random.randint(50, ALTURA - 100),
            "vel_x": random.choice([-2, -1, 1, 2]),
            "vel_y": random.choice([-1, 1])
        })
    return o

def reset():
    return 100, ALTURA//2 - 55, criar_moedas(), criar_monstros(), 0, False, 300  # tempo inicial 300

player_x, player_y, coins, obstacles, score, vitoria, tempo = reset()
portal_x = MUNDO_LARGURA - 150
portal_y = ALTURA // 2 - 40
player_vel = 5
clock = pygame.time.Clock()

# ---------- Loop Principal ----------
rodando = True
while rodando:
    dt = clock.tick(60) / 1000  # tempo em segundos para contagem regressiva
    for e in pygame.event.get():
        if e.type == pygame.QUIT:
            rodando = False
        elif e.type == pygame.KEYDOWN:
            if estado == TELA_INICIAL and e.key == pygame.K_RETURN:
                estado = TELA_HISTORIA
            elif estado == TELA_HISTORIA and e.key == pygame.K_SPACE:
                estado = TELA_INSTRUCOES
            elif estado == TELA_INSTRUCOES and e.key == pygame.K_SPACE:
                estado = JOGANDO
                som_tela_inicial.stop()
                som_jogo_fundo.play(-1)
            elif estado == TELA_VITORIA:
                if e.key == pygame.K_r:
                    player_x, player_y, coins, obstacles, score, vitoria, tempo = reset()
                    estado = JOGANDO
                    som_jogo_fundo.play(-1)
                elif e.key == pygame.K_q:
                    rodando = False

    # -------- Atualizações --------
    if estado == JOGANDO and not vitoria:
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT]  and player_x > 0:                    player_x -= player_vel
        if keys[pygame.K_RIGHT] and player_x < MUNDO_LARGURA - 110:  player_x += player_vel
        if keys[pygame.K_UP]    and player_y > 0:                    player_y -= player_vel
        if keys[pygame.K_DOWN]  and player_y < ALTURA - 110:         player_y += player_vel

        for c in coins:
            if not c["collected"] and \
               (player_x < c["x"] + 40 and player_x + 110 > c["x"] and
                player_y < c["y"] + 40 and player_y + 110 > c["y"]):
                c["collected"] = True
                score += 1
                som_coin.play()

        for o in obstacles:
            o["x"] += o["vel_x"]
            o["y"] += o["vel_y"]
            if o["x"] <= 0 or o["x"] >= MUNDO_LARGURA - 50: o["vel_x"] *= -1
            if o["y"] <= 0 or o["y"] >= ALTURA - 50:       o["vel_y"] *= -1
            if (player_x < o["x"] + 50 and player_x + 110 > o["x"] and
                player_y < o["y"] + 50 and player_y + 110 > o["y"]):
                player_x, player_y = 100, ALTURA//2 - 55
                som_monstro.play()

        # Colisão com portal
        if (player_x < portal_x + 80 and player_x + 110 > portal_x and
            player_y < portal_y + 80 and player_y + 110 > portal_y):
            vitoria = True
            estado = TELA_VITORIA
            som_jogo_fundo.stop()

        # Atualizar tempo
        tempo -= dt
        if tempo <= 0:
            player_x, player_y, coins, obstacles, score, vitoria, tempo = reset()

    # -------- Desenho do mundo --------
    offset_x = max(0, min(player_x - LARGURA//2, MUNDO_LARGURA - LARGURA))
    tela.blit(bg_img, (-offset_x, 0))
    for c in coins:
        if not c["collected"]:
            tela.blit(coin_img, (c["x"] - offset_x, c["y"]))
    for o in obstacles:
        tela.blit(obstacle_img, (o["x"] - offset_x, o["y"]))
    tela.blit(portal_img, (portal_x - offset_x, portal_y))
    tela.blit(player_img, (player_x - offset_x, player_y))

    # Mostrar pontuação e tempo
    if estado == JOGANDO:
        s = font.render(f"Score: {score}", True, (255,255,255))
        tela.blit(s, (10, 10))
        tempo_text = retro_small.render(f"Tempo: {int(tempo)}s", True, AMARELO)
        tela.blit(tempo_text, (LARGURA - tempo_text.get_width() - 10, 10))

    # -------- Telas --------
    if estado == TELA_INICIAL:
        t = win_font.render("Demo Jogo 2D - Fada", True, AMARELO)
        i = font.render("Pressione ENTER para História", True, (255,255,255))
        tela.blit(t, (LARGURA//2 - t.get_width()//2, ALTURA//2 - 100))
        tela.blit(i, (LARGURA//2 - i.get_width()//2, ALTURA//2 + 20))

    elif estado == TELA_HISTORIA:
        overlay = pygame.Surface((LARGURA - 120, ALTURA - 220), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        tela.blit(overlay, (60, 110))

        historia_font = fonte_retro(20)
        historia_font.set_bold(True)
        lines = [
            "No distante universo de estrelas,",
            "uma pequena fada precisa coletar",
            "todas as moedas douradas antes do tempo acabar.",
            "Cuidado com os monstros espaciais!",
            "Pressione ESPAÇO para continuar..."
        ]
        y = 140
        for l in lines:
            txt = historia_font.render(l, True, AMARELO)
            tela.blit(txt, (LARGURA//2 - txt.get_width()//2, y))
            y += 35

    elif estado == TELA_INSTRUCOES:
        overlay = pygame.Surface((LARGURA - 120, ALTURA - 220), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        tela.blit(overlay, (60, 110))

        retro_small.set_bold(True)
        lines = [
            "INSTRUÇÕES",
            "Use as SETAS para mover a personagem.",
            "Colete TODAS as MOEDAS douradas.",
            "Evite os MONSTROS – eles te reiniciam.",
            "Entre no PORTAL para vencer.",
            "Pressione ESPAÇO para começar!"
        ]
        y = 140
        for l in lines:
            txt = retro_small.render(l, True, AMARELO)
            tela.blit(txt, (LARGURA//2 - txt.get_width()//2, y))
            y += 35

    elif estado == TELA_VITORIA:
        w = win_font.render("Você Venceu!", True, AMARELO)
        r = font.render("Pressione R para jogar novamente ou Q para sair", True, (255,255,255))
        tela.blit(w, (LARGURA//2 - w.get_width()//2, ALTURA//2 - 60))
        tela.blit(r, (LARGURA//2 - r.get_width()//2, ALTURA//2 + 40))

    pygame.display.flip()

pygame.quit()
sys.exit()
