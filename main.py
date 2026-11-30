import math
import pygame

pygame.init()
tela = pygame.display.set_mode((600, 400))
pygame.display.set_caption("Pac-Man")
relogio = pygame.time.Clock()
bloco = 40

fonte_placar = pygame.font.SysFont(None, 28)
fonte_titulo = pygame.font.SysFont(None, 72)
fonte_instrucao = pygame.font.SysFont(None, 32)

mapa = [
    "###############",
    "#......#......#",
    "#.##.#.#.#.##.#",
    "#....#...#....#",
    "#.##...#...##.#",
    "#....#.#.#....#",
    "#.##.#...#.##.#",
    "#.#..#.#.#..#.#",
    "#.............#",
    "###############",
]

setas = {
    pygame.K_LEFT: (-1, 0),
    pygame.K_RIGHT: (1, 0),
    pygame.K_UP: (0, -1),
    pygame.K_DOWN: (0, 1),
}


def iniciar_jogo():
    paredes = []
    pontos = []
    for y, linha in enumerate(mapa):
        for x, c in enumerate(linha):
            retangulo = pygame.Rect(x * bloco, y * bloco, bloco, bloco)
            if c == "#":
                paredes.append(retangulo)
            else:
                pontos.append(retangulo.inflate(-32, -32))

    pac = pygame.Rect(7 * bloco, 8 * bloco, bloco, bloco)
    direcao = proxima_direcao = (0, 0)
    fantasmas = [
        [pygame.Rect(13 * bloco, bloco, bloco, bloco), (-1, 0), "red", 0],
        [pygame.Rect(bloco, bloco, bloco, bloco), (1, 0), "hotpink", 4],
    ]
    return paredes, pontos, pac, direcao, proxima_direcao, fantasmas, 0


def livre(retangulo, direcao, paredes):
    novo = retangulo.move(direcao[0] * bloco, direcao[1] * bloco)
    return novo.collidelist(paredes) < 0


def alinhado(retangulo):
    return retangulo.x % bloco == 0 and retangulo.y % bloco == 0


def escolher(retangulo, direcao, alvo, paredes):
    opcoes = []
    for opcao in setas.values():
        proximo_bloco = retangulo.move(opcao[0] * bloco, opcao[1] * bloco)
        if opcao != (-direcao[0], -direcao[1]) and livre(retangulo, opcao, paredes):
            distancia = math.dist(proximo_bloco.center, alvo)
            opcoes.append((distancia, opcao))
    if not opcoes:
        return (-direcao[0], -direcao[1])
    return min(opcoes)[1]


paredes, pontos, pac, direcao, proxima_direcao, fantasmas, pontuacao = iniciar_jogo()
rodando = True
estado = "JOGANDO"

while rodando:
    for evento in pygame.event.get():
        if evento.type == pygame.QUIT:
            rodando = False
        if evento.type == pygame.KEYDOWN:
            if evento.key == pygame.K_e:
                rodando = False
            elif estado == "JOGANDO" and evento.key in setas:
                proxima_direcao = setas[evento.key]
            elif estado in ("GAME_OVER", "VITORIA") and evento.key == pygame.K_r:
                paredes, pontos, pac, direcao, proxima_direcao, fantasmas, pontuacao = iniciar_jogo()
                estado = "JOGANDO"

    if estado == "JOGANDO":
        if alinhado(pac) and livre(pac, proxima_direcao, paredes):
            direcao = proxima_direcao
        if not alinhado(pac) or livre(pac, direcao, paredes):
            pac.x += direcao[0] * 5
            pac.y += direcao[1] * 5

        indice_ponto = pac.collidelist(pontos)
        if indice_ponto >= 0:
            pontos.pop(indice_ponto)
            pontuacao += 10

        if len(pontos) == 0:
            estado = "VITORIA"

        dx, dy = direcao
        for fantasma in fantasmas:
            retangulo, dir_fantasma, cor, antecipacao = fantasma
            if alinhado(retangulo):
                alvo = pac.move(dx * bloco * antecipacao, dy * bloco * antecipacao)
                fantasma[1] = dir_fantasma = escolher(retangulo, dir_fantasma, alvo.center, paredes)
            retangulo.x += dir_fantasma[0] * 4
            retangulo.y += dir_fantasma[1] * 4
            if pac.inflate(-16, -16).colliderect(retangulo):
                estado = "GAME_OVER"

    tela.fill("black")

    for retangulo in paredes:
        pygame.draw.rect(tela, "mediumblue", retangulo)
    for ponto in pontos:
        pygame.draw.circle(tela, "wheat", ponto.center, 4)

    cx, cy = pac.center
    pygame.draw.circle(tela, "yellow", (cx, cy), 17)

    dx, dy = direcao
    abertura = pygame.time.get_ticks() // 80 % 3 * 8
    boca_p1 = (cx + dx * 20 - dy * abertura, cy + dy * 20 + dx * abertura)
    boca_p2 = (cx + dx * 20 + dy * abertura, cy + dy * 20 - dx * abertura)
    pygame.draw.polygon(tela, "black", [(cx, cy), boca_p1, boca_p2])

    for retangulo, dir_fantasma, cor, antecipacao in fantasmas:
        pygame.draw.circle(tela, cor, retangulo.center, 17)
        corpo = retangulo.inflate(-6, -20).move(0, 8)
        pygame.draw.rect(tela, cor, corpo)

        for lado in (-7, 7):
            x, y = retangulo.move(lado, -3).center
            pygame.draw.circle(tela, "white", (x, y), 6)
            pupila = (x + dir_fantasma[0] * 3, y + dir_fantasma[1] * 3)
            pygame.draw.circle(tela, "blue", pupila, 3)

    txt_placar = fonte_placar.render(f"Pontos: {pontuacao}", True, "white")
    tela.blit(txt_placar, (12, 10))

    if estado in ("GAME_OVER", "VITORIA"):
        overlay = pygame.Surface((600, 400), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 170))
        tela.blit(overlay, (0, 0))

        titulo = "GAME OVER" if estado == "GAME_OVER" else "VOCÊ VENCEU!"
        cor = "red" if estado == "GAME_OVER" else "yellow"

        txt_titulo = fonte_titulo.render(titulo, True, cor)
        txt_restart = fonte_instrucao.render("[R] Reiniciar   |   [E] Sair", True, "white")

        tela.blit(txt_titulo, txt_titulo.get_rect(center=(300, 175)))
        tela.blit(txt_restart, txt_restart.get_rect(center=(300, 230)))

    pygame.display.flip()
    relogio.tick(60)

pygame.quit()