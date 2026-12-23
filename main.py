
import math
import random
import sys
from functools import lru_cache

import pygame


# ============================================================
# CONFIGURACOES GERAIS
# ============================================================

LARGURA = 1100
ALTURA = 850
FPS = 60

CENTRO_X = LARGURA // 2
TOPO_ARVORE_Y = 155
ALTURA_ARVORE = 440
BASE_ARVORE_Y = TOPO_ARVORE_Y + ALTURA_ARVORE

QUANTIDADE_CAMADAS = 8
PONTOS_POR_CAMADA = 950

VELOCIDADE_ROTACAO = 0.32
FUNDO = (2, 3, 8)

pygame.init()
pygame.display.set_caption("Christmas Tree 3D")
tela = pygame.display.set_mode((LARGURA, ALTURA))
relogio = pygame.time.Clock()

fonte_particulas = pygame.font.SysFont("consolas", 13, bold=True)

camada_luzes = pygame.Surface((LARGURA, ALTURA), pygame.SRCALPHA)
camada_estrela = pygame.Surface((150, 150), pygame.SRCALPHA)

executando = True
pausado = False
velocidade_rotacao = VELOCIDADE_ROTACAO


# ============================================================
# FUNCOES AUXILIARES
# ============================================================

def limitar(valor, minimo, maximo):
    return max(minimo, min(maximo, valor))


@lru_cache(maxsize=12000)
def obter_textura_particula(caractere, vermelho, verde, azul):
    return fonte_particulas.render(
        caractere,
        True,
        (vermelho, verde, azul)
    )


def projetar_3d(x, y, z, tempo):
    angulo = tempo * velocidade_rotacao
    cos_a = math.cos(angulo)
    sin_a = math.sin(angulo)

    novo_x = x * cos_a - z * sin_a
    novo_z = x * sin_a + z * cos_a

    distancia_camera = 650
    perspectiva = distancia_camera / (distancia_camera + novo_z)

    tela_x = CENTRO_X + novo_x * perspectiva
    tela_y = TOPO_ARVORE_Y + y * perspectiva

    return tela_x, tela_y, perspectiva, novo_z


def desenhar_texto_central(texto, y, cor=(220, 225, 240)):
    superficie = fonte_particulas.render(texto, True, cor)
    tela.blit(
        superficie,
        (CENTRO_X - superficie.get_width() // 2, y)
    )


# ============================================================
# CEU ESTRELADO
# ============================================================

estrelas = []

for _ in range(240):
    estrelas.append({
        "x": random.randint(0, LARGURA),
        "y": random.randint(0, ALTURA),
        "raio": random.choice([1, 1, 1, 2, 2, 3]),
        "brilho_base": random.randint(100, 230),
        "fase": random.uniform(0, math.tau),
        "velocidade": random.uniform(0.7, 2.0)
    })


def desenhar_estrelas(tempo):
    for estrela in estrelas:
        pulsacao = (
            0.72
            + 0.28 * math.sin(
                tempo * estrela["velocidade"] + estrela["fase"]
            )
        )

        brilho = int(estrela["brilho_base"] * pulsacao)
        brilho = limitar(brilho, 65, 255)

        cor = (brilho, brilho, min(255, brilho + 8))

        pygame.draw.circle(
            tela,
            cor,
            (estrela["x"], estrela["y"]),
            estrela["raio"]
        )


# ============================================================
# CONSTRUCAO DA ARVORE DE PARTICULAS
# ============================================================

def criar_arvore():
    pontos = []
    altura_camada = ALTURA_ARVORE / QUANTIDADE_CAMADAS

    for camada in range(QUANTIDADE_CAMADAS):
        inicio_y = camada * altura_camada
        fim_y = inicio_y + altura_camada + 5

        raio_maximo = 24 + camada * 24

        for _ in range(PONTOS_POR_CAMADA):
            progresso = random.random()
            y = inicio_y + progresso * (fim_y - inicio_y)

            limite = raio_maximo * (0.25 + 0.75 * progresso)

            angulo = random.uniform(0, math.tau)

            ondulacao = (
                1
                + 0.09 * math.sin(angulo * 11 + camada)
                + 0.035 * math.sin(angulo * 19 + camada * 0.7)
            )

            limite *= ondulacao

            if random.random() < 0.72:
                raio = limite * random.uniform(0.78, 1.0)
            else:
                raio = limite * math.sqrt(random.random())

            x = raio * math.cos(angulo)
            z = raio * math.sin(angulo)

            verde = random.randint(105, 235)
            vermelho = random.randint(0, 7)
            azul = random.randint(0, 12)

            caractere = random.choices(
                [".", "*", "+", ":", "^"],
                weights=[18, 24, 30, 16, 12],
                k=1
            )[0]

            pontos.append((
                x, y, z,
                vermelho, verde, azul,
                caractere
            ))

    return pontos


arvore = criar_arvore()


def desenhar_arvore(tempo):
    projetados = []

    for ponto in arvore:
        x, y, z, vermelho, verde, azul, caractere = ponto

        px, py, perspectiva, profundidade = projetar_3d(
            x, y, z, tempo
        )

        intensidade = limitar(0.55 + perspectiva * 0.35, 0.55, 1.0)

        cor = (
            int(vermelho * intensidade),
            int(verde * intensidade),
            int(azul * intensidade)
        )

        projetados.append((
            profundidade,
            int(px),
            int(py),
            cor,
            caractere
        ))

    projetados.sort(key=lambda item: item[0], reverse=True)

    for _, x, y, cor, caractere in projetados:
        if -20 <= x <= LARGURA + 20 and -20 <= y <= ALTURA + 20:
            textura = obter_textura_particula(
                caractere, cor[0], cor[1], cor[2]
            )
            tela.blit(textura, (x, y))


# ============================================================
# ENFEITES COLORIDOS
# ============================================================

def criar_enfeites():
    enfeites = []
    cores = [
        (225, 35, 48),
        (255, 190, 35),
        (35, 115, 255),
        (235, 235, 220),
        (190, 65, 210)
    ]

    for _ in range(62):
        y = random.uniform(35, ALTURA_ARVORE - 12)
        progresso = y / ALTURA_ARVORE
        raio_maximo = 24 + progresso * 168

        raio = raio_maximo * random.uniform(0.78, 0.98)
        angulo = random.uniform(0, math.tau)

        enfeites.append({
            "x": raio * math.cos(angulo),
            "y": y,
            "z": raio * math.sin(angulo),
            "cor": random.choice(cores),
            "tamanho": random.randint(4, 7),
            "fase": random.uniform(0, math.tau)
        })

    return enfeites


enfeites = criar_enfeites()


def desenhar_enfeites(tempo):
    projetados = []

    for bola in enfeites:
        px, py, perspectiva, profundidade = projetar_3d(
            bola["x"], bola["y"], bola["z"], tempo
        )

        tamanho = max(2, int(bola["tamanho"] * perspectiva))

        projetados.append((
            profundidade,
            int(px),
            int(py),
            tamanho,
            bola["cor"],
            bola["fase"]
        ))

    projetados.sort(key=lambda item: item[0], reverse=True)

    for _, x, y, tamanho, cor, fase in projetados:
        if not (-15 <= x <= LARGURA + 15 and -15 <= y <= ALTURA + 15):
            continue

        pygame.draw.circle(
            tela,
            tuple(int(c * 0.35) for c in cor),
            (x + 2, y + 2),
            tamanho + 1
        )

        pygame.draw.circle(tela, cor, (x, y), tamanho)

        brilho = 0.72 + 0.28 * math.sin(tempo * 2.5 + fase)
        cor_reflexo = tuple(
            limitar(int(c + 75 * brilho), 0, 255)
            for c in cor
        )

        pygame.draw.circle(
            tela,
            cor_reflexo,
            (x - max(1, tamanho // 3), y - max(1, tamanho // 3)),
            max(1, tamanho // 3)
        )


# ============================================================
# LUZES PISCA-PISCA EM ESPIRAL
# ============================================================

def criar_luzes():
    luzes = []
    cores = [
        (255, 205, 65),
        (255, 55, 65),
        (65, 145, 255),
        (255, 250, 220),
        (90, 255, 145)
    ]

    quantidade = 76

    for i in range(quantidade):
        y = 18 + (i / (quantidade - 1)) * (ALTURA_ARVORE - 25)
        progresso = y / ALTURA_ARVORE
        raio_maximo = 24 + progresso * 168

        angulo = y * 0.067
        raio = raio_maximo * 0.91

        luzes.append({
            "x": raio * math.cos(angulo),
            "y": y,
            "z": raio * math.sin(angulo),
            "cor": cores[i % len(cores)],
            "fase": random.uniform(0, math.tau)
        })

    return luzes


luzes = criar_luzes()


def desenhar_luzes(tempo):
    camada_luzes.fill((0, 0, 0, 0))
    projetados = []

    for luz in luzes:
        px, py, perspectiva, profundidade = projetar_3d(
            luz["x"], luz["y"], luz["z"], tempo
        )

        pulsacao = (
            0.5
            + 0.5 * math.sin(tempo * 4.2 + luz["fase"])
        )

        projetados.append((
            profundidade,
            int(px),
            int(py),
            max(2, int((3 + pulsacao * 2) * perspectiva)),
            luz["cor"],
            pulsacao
        ))

    projetados.sort(key=lambda item: item[0], reverse=True)

    for _, x, y, tamanho, cor, pulsacao in projetados:
        if not (-25 <= x <= LARGURA + 25 and -25 <= y <= ALTURA + 25):
            continue

        alpha = int(20 + pulsacao * 75)
        raio_halo = 5 + int(pulsacao * 7)

        pygame.draw.circle(
            camada_luzes,
            (*cor, alpha),
            (x, y),
            raio_halo
        )

        cor_lampada = tuple(
            limitar(int(c * (0.68 + pulsacao * 0.32)), 0, 255)
            for c in cor
        )

        pygame.draw.circle(
            camada_luzes,
            (*cor_lampada, 255),
            (x, y),
            tamanho
        )

        pygame.draw.circle(
            camada_luzes,
            (255, 255, 245, 230),
            (x - 1, y - 1),
            max(1, tamanho // 2)
        )

    tela.blit(camada_luzes, (0, 0))


# ============================================================
# ESTRELA DOURADA DO TOPO
# ============================================================

def desenhar_estrela(tempo):
    centro_x = CENTRO_X
    centro_y = 125

    pulsacao = 0.5 + 0.5 * math.sin(tempo * 3.1)
    raio_externo = 25 + pulsacao * 3
    raio_interno = 11 + pulsacao

    camada_estrela.fill((0, 0, 0, 0))

    pygame.draw.circle(
        camada_estrela,
        (255, 175, 25, 18),
        (75, 75),
        67
    )

    pygame.draw.circle(
        camada_estrela,
        (255, 195, 45, 30),
        (75, 75),
        49
    )

    pygame.draw.circle(
        camada_estrela,
        (255, 225, 115, 45),
        (75, 75),
        32
    )

    tela.blit(
        camada_estrela,
        (centro_x - 75, centro_y - 75)
    )

    pontos = []

    for i in range(10):
        angulo = -math.pi / 2 + i * math.pi / 5
        raio = raio_externo if i % 2 == 0 else raio_interno

        x = centro_x + math.cos(angulo) * raio
        y = centro_y + math.sin(angulo) * raio

        pontos.append((int(x), int(y)))

    pygame.draw.polygon(tela, (255, 175, 20), pontos)
    pygame.draw.polygon(tela, (255, 225, 100), pontos, 2)
    pygame.draw.circle(tela, (255, 255, 225), (centro_x, centro_y), 5)


# ============================================================
# PRESENTES 3D
# ============================================================

def criar_presentes():
    presentes = []

    configuracoes = [
        (145, 65, 34, 30, (190, 25, 38)),
        (178, 105, 43, 36, (225, 165, 30)),
        (150, 150, 31, 27, (20, 115, 58)),
        (188, 195, 39, 33, (175, 25, 40)),
        (158, 245, 35, 29, (215, 155, 25)),
        (180, 285, 30, 26, (20, 105, 55)),
        (125, 325, 28, 25, (190, 30, 42))
    ]

    for raio, angulo, largura, altura, cor in configuracoes:
        rad = math.radians(angulo)

        presentes.append({
            "x": raio * math.cos(rad),
            "z": raio * math.sin(rad),
            "largura": largura,
            "profundidade": largura * 0.82,
            "altura": altura,
            "cor": cor
        })

    return presentes


presentes = criar_presentes()


def desenhar_presentes(tempo):
    faces_todas = []
    detalhes = []

    for presente in presentes:
        x = presente["x"]
        z = presente["z"]

        largura = presente["largura"]
        profundidade = presente["profundidade"]
        altura = presente["altura"]
        cor = presente["cor"]

        hx = largura / 2
        hz = profundidade / 2

        topo = ALTURA_ARVORE - altura
        base = ALTURA_ARVORE

        vertices = [
            (x - hx, topo, z - hz),
            (x + hx, topo, z - hz),
            (x + hx, topo, z + hz),
            (x - hx, topo, z + hz),
            (x - hx, base, z - hz),
            (x + hx, base, z - hz),
            (x + hx, base, z + hz),
            (x - hx, base, z + hz)
        ]

        projetados = [
            projetar_3d(vx, vy, vz, tempo)
            for vx, vy, vz in vertices
        ]

        definicoes_faces = [
            ([0, 1, 2, 3], cor),
            ([3, 2, 6, 7], tuple(int(c * 0.72) for c in cor)),
            ([1, 2, 6, 5], tuple(int(c * 0.55) for c in cor)),
            ([0, 3, 7, 4], tuple(int(c * 0.48) for c in cor)),
            ([0, 1, 5, 4], tuple(int(c * 0.66) for c in cor))
        ]

        for indices, cor_face in definicoes_faces:
            profundidade_media = sum(
                projetados[i][3] for i in indices
            ) / len(indices)

            pontos = [
                (int(projetados[i][0]), int(projetados[i][1]))
                for i in indices
            ]

            faces_todas.append((
                profundidade_media,
                pontos,
                cor_face
            ))

        topo_centro = (
            sum(projetados[i][0] for i in range(4)) / 4,
            sum(projetados[i][1] for i in range(4)) / 4
        )

        frente_topo = (
            (projetados[2][0] + projetados[3][0]) / 2,
            (projetados[2][1] + projetados[3][1]) / 2
        )

        frente_base = (
            (projetados[6][0] + projetados[7][0]) / 2,
            (projetados[6][1] + projetados[7][1]) / 2
        )

        detalhes.append((
            sum(p[3] for p in projetados) / len(projetados),
            projetados,
            topo_centro,
            frente_topo,
            frente_base,
            altura
        ))

    faces_todas.sort(key=lambda item: item[0], reverse=True)

    for _, pontos, cor_face in faces_todas:
        pygame.draw.polygon(tela, cor_face, pontos)

        pygame.draw.polygon(
            tela,
            tuple(limitar(c + 28, 0, 255) for c in cor_face),
            pontos,
            1
        )

    detalhes.sort(key=lambda item: item[0], reverse=True)

    dourado = (255, 205, 75)

    for _, projetados, centro_topo, frente_topo, frente_base, altura in detalhes:

        for inicio, fim in ((0, 2), (1, 3)):
            pygame.draw.line(
                tela,
                dourado,
                (int(projetados[inicio][0]), int(projetados[inicio][1])),
                (int(projetados[fim][0]), int(projetados[fim][1])),
                3
            )

        pygame.draw.line(
            tela,
            dourado,
            (int(frente_topo[0]), int(frente_topo[1])),
            (int(frente_base[0]), int(frente_base[1])),
            3
        )

        centro = (int(centro_topo[0]), int(centro_topo[1]))
        tamanho_laco = max(5, int(altura * 0.13))

        pygame.draw.ellipse(
            tela,
            (255, 220, 120),
            (
                centro[0] - tamanho_laco * 2,
                centro[1] - tamanho_laco // 2,
                tamanho_laco * 2,
                tamanho_laco
            ),
            2
        )

        pygame.draw.ellipse(
            tela,
            (255, 220, 120),
            (
                centro[0],
                centro[1] - tamanho_laco // 2,
                tamanho_laco * 2,
                tamanho_laco
            ),
            2
        )

        pygame.draw.circle(
            tela,
            (255, 235, 155),
            centro,
            max(2, tamanho_laco // 2)
        )


# ============================================================
# BASE NEVADA E CHAO
# ============================================================

def desenhar_base_nevada(tempo):
    pontos_externos = []
    pontos_internos = []

    raio_externo = 205
    raio_interno = 190

    for i in range(100):
        angulo = math.tau * i / 100

        x = raio_externo * math.cos(angulo)
        z = raio_externo * math.sin(angulo)

        px, py, _, _ = projetar_3d(
            x, ALTURA_ARVORE + 5, z, tempo
        )

        pontos_externos.append((int(px), int(py)))

    for i in range(100):
        angulo = math.tau * i / 100

        x = raio_interno * math.cos(angulo)
        z = raio_interno * math.sin(angulo)

        px, py, _, _ = projetar_3d(
            x, ALTURA_ARVORE + 4, z, tempo
        )

        pontos_internos.append((int(px), int(py)))

    pygame.draw.polygon(
        tela,
        (24, 31, 48),
        pontos_externos
    )

    pygame.draw.polygon(
        tela,
        (70, 83, 105),
        pontos_externos,
        2
    )

    pygame.draw.polygon(
        tela,
        (205, 220, 238),
        pontos_internos
    )

    pygame.draw.polygon(
        tela,
        (245, 250, 255),
        pontos_internos,
        2
    )

    for i in range(95):
        angulo = i * 2.399963
        distancia = 18 + ((i * 47) % 165)

        x = distancia * math.cos(angulo)
        z = distancia * math.sin(angulo)

        px, py, perspectiva, _ = projetar_3d(
            x, ALTURA_ARVORE + 3, z, tempo
        )

        tamanho = max(1, int(1.7 * perspectiva))

        pygame.draw.circle(
            tela,
            (245, 250, 255),
            (int(px), int(py)),
            tamanho
        )


def desenhar_chao_nevado():
    for i in range(90):
        y = ALTURA - 90 + i
        intensidade = int(10 + (i / 90) * 22)

        pygame.draw.line(
            tela,
            (intensidade, intensidade + 5, intensidade + 12),
            (0, y),
            (LARGURA, y)
        )


# ============================================================
# NEVE CAINDO
# ============================================================

def criar_neve_caindo(quantidade=190):
    particulas = []

    for _ in range(quantidade):
        particulas.append({
            "x": random.uniform(0, LARGURA),
            "y": random.uniform(0, ALTURA),
            "velocidade": random.uniform(35, 115),
            "tamanho": random.choice([1, 1, 2, 2, 3]),
            "fase": random.uniform(0, math.tau),
            "profundidade": random.uniform(0.55, 1.45)
        })

    return particulas


neve_caindo = criar_neve_caindo()


def desenhar_neve_caindo(tempo, delta):
    for floco in neve_caindo:
        floco["y"] += floco["velocidade"] * delta

        movimento_lateral = (
            math.sin(tempo * 1.3 + floco["fase"]) * 24
        )

        x = floco["x"] + movimento_lateral

        if floco["y"] > ALTURA + 8:
            floco["y"] = random.uniform(-50, -5)
            floco["x"] = random.uniform(0, LARGURA)

        if x < 0:
            x += LARGURA
        elif x > LARGURA:
            x -= LARGURA

        tamanho = max(
            1,
            int(floco["tamanho"] * floco["profundidade"])
        )

        brilho = int(
            limitar(175 + 55 * floco["profundidade"], 175, 255)
        )

        pygame.draw.circle(
            tela,
            (brilho, brilho, min(255, brilho + 3)),
            (int(x), int(floco["y"])),
            tamanho
        )


# ============================================================
# INFORMACOES E CONTROLES
# ============================================================

def desenhar_interface():
    desenhar_texto_central(
        "Valeu Natalina",
        18,
        (190, 205, 230)
    )

    estado = "PAUSADO" if pausado else "ANIMACAO ATIVA"

    desenhar_texto_central(
        f"{estado}  |  ESPACO: PAUSAR  |  SETAS: ROTACAO",
        ALTURA - 27,
        (145, 155, 180)
    )


def tratar_eventos():
    global executando, pausado, velocidade_rotacao

    for evento in pygame.event.get():

        if evento.type == pygame.QUIT:
            executando = False

        elif evento.type == pygame.KEYDOWN:

            if evento.key == pygame.K_ESCAPE:
                executando = False

            elif evento.key == pygame.K_SPACE:
                pausado = not pausado

            elif evento.key == pygame.K_RIGHT:
                velocidade_rotacao += 0.08

            elif evento.key == pygame.K_LEFT:
                velocidade_rotacao = max(
                    0.0,
                    velocidade_rotacao - 0.08
                )

            elif evento.key == pygame.K_r:
                velocidade_rotacao = VELOCIDADE_ROTACAO


# ============================================================
# LOOP PRINCIPAL
# ============================================================

def main():
    global executando

    inicio = pygame.time.get_ticks()
    tempo_pausado = 0.0
    ultimo_tick = pygame.time.get_ticks()

    while executando:

        tratar_eventos()

        agora = pygame.time.get_ticks()
        delta = min((agora - ultimo_tick) / 1000.0, 0.05)
        ultimo_tick = agora

        if not pausado:
            tempo = (agora - inicio) / 1000.0 - tempo_pausado
        else:
            tempo_pausado += delta
            tempo = (agora - inicio) / 1000.0 - tempo_pausado

        tela.fill(FUNDO)

        desenhar_chao_nevado()
        desenhar_estrelas(tempo)

        desenhar_base_nevada(tempo)
        desenhar_arvore(tempo)
        desenhar_presentes(tempo)
        desenhar_enfeites(tempo)
        desenhar_luzes(tempo)
        desenhar_estrela(tempo)

        if not pausado:
            desenhar_neve_caindo(tempo, delta)
        else:
            desenhar_neve_caindo(tempo, 0)

        desenhar_interface()

        pygame.display.flip()
        relogio.tick(FPS)

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    try:
        main()

    except Exception as erro:
        pygame.quit()

        print("\nOcorreu um erro durante a execucao:")
        print(f"{type(erro).__name__}: {erro}")

        raise
