import pygame
import sys
import random
import json
import os

# Inicializa o pygame e o som
pygame.init()
pygame.mixer.init()

# Configuracoes da janela do jogo
LARGURA_TELA = 1280
ALTURA_TELA = 720
tela = pygame.display.set_mode((LARGURA_TELA, ALTURA_TELA))
pygame.display.set_caption("ASTROSTRIKE - Jason Ferraz")

relogio = pygame.time.Clock()

# Cores do sistema
BRANCO = (255, 255, 255)
CINZA_CLARO = (210, 215, 225)
CINZA_BOTÃO = (160, 165, 175)
VERDE = (0, 255, 100)
VERMELHO = (255, 50, 50)
AMARELO = (255, 255, 0)
AZUL_REGISTRO = (15, 15, 35)
COR_OVERLAY = (10, 10, 25)

# Tenta carregar as fontes customizadas da pasta assets
try:
    fonte_menu = pygame.font.Font("assets/fontes/titulo.ttf", 26)
    fonte_titulo = pygame.font.Font("assets/fontes/titulo.ttf", 45)
    fonte_texto = pygame.font.Font("assets/fontes/placar.ttf", 16)
    fonte_placar = pygame.font.Font("assets/fontes/placar.ttf", 18)
    fonte_micro = pygame.font.Font("assets/fontes/placar.ttf", 12)
except Exception as e:
    print(f"Fontes TTF nao encontradas, usando o padrao do sistema: {e}")
    fonte_titulo = pygame.font.SysFont("Impact", 50)
    fonte_menu = pygame.font.SysFont("Impact", 32)
    fonte_texto = pygame.font.SysFont("Consolas", 20)
    fonte_placar = pygame.font.SysFont("Consolas", 22, bold=True)
    fonte_micro = pygame.font.SysFont("Consolas", 14, italic=True)

# Carrega as imagens do jogo
imagem_fundo_menu = pygame.image.load("assets/imagens/fundo_menu.png").convert()
imagem_fundo_menu = pygame.transform.scale(imagem_fundo_menu, (LARGURA_TELA, ALTURA_TELA))

imagem_fundo_jogo = pygame.image.load("assets/imagens/fundo_jogo.png").convert()
imagem_fundo_jogo = pygame.transform.scale(imagem_fundo_jogo, (LARGURA_TELA, ALTURA_TELA))

imagem_jogador = pygame.image.load("assets/imagens/jogador.png").convert_alpha()
imagem_tiro = pygame.image.load("assets/imagens/tiro.png").convert_alpha()

imagem_pequeno_base = pygame.image.load("assets/imagens/inimigo_pequeno.png").convert_alpha()
imagem_medio_base = pygame.image.load("assets/imagens/inimigo_medio.png").convert_alpha()
imagem_grande_base = pygame.image.load("assets/imagens/inimigo_grande.png").convert_alpha()

imagem_chefao_base = pygame.image.load("assets/imagens/chefao.png").convert_alpha()
imagem_powerup_base = pygame.image.load("assets/imagens/powerup.png").convert_alpha()

try:
    imagem_tiro_chefao = pygame.image.load("assets/imagens/tiro_chefao.png").convert_alpha()
except:
    imagem_tiro_chefao = pygame.transform.flip(imagem_tiro, False, True)

# Carrega os efeitos sonoros
try:
    pygame.mixer.music.load("assets/sons/musica_fundo.mid")
    som_tiro = pygame.mixer.Sound("assets/sons/som_tiro.ogg")
    som_explosao = pygame.mixer.Sound("assets/sons/som_explosao.ogg")
except Exception as e:
    class SomMudo:
        def play(self): pass
    som_tiro = SomMudo()
    som_explosao = SomMudo()

pygame.mixer.music.set_volume(0.3)
som_tiro.set_volume(0.4)
som_explosao.set_volume(0.5)

# Estados do jogo
MENU = 0
JOGANDO = 1
VITORIA = 2
DERROTA = 3
TELA_CONTROLES = 4
TELA_RANKING = 5
TELA_SISTEMA = 6
CONFIRMACAO_SAIR = 7
estado_atual = MENU
estado_anterior = MENU

# Listas de opcoes para os menus
opcoes_menu = ["JOGAR", "CONTROLES", "RANKING", "SISTEMA", "SAIR"]
indice_selecionado = 0

indice_controles = 0
indice_ranking = 0
opcoes_sistema = ["REDEFINIR RANKING", "VOLTAR AO MENU"]
indice_sistema = 0
opcoes_sair = ["NÃO", "SIM"]
indice_sair = 0

# Variaveis de controle e regras
PONTOS_PARA_BOSS = 30
vidas = 3
pontuacao = 0
tiro_duplo_ativo = False
chefao_ativo = False

# Sistema de cronometro e dados do jogador
tempo_inicial = 0
tempo_final_formatado = ""
nome_jogador_atual = ""
ranking_salvo = False

# Funcoes para salvar e ler os tempos do arquivo JSON
def carregar_ranking():
    if not os.path.exists("ranking.json"):
        return []
    try:
        with open("ranking.json", "r") as f:
            return json.load(f)
    except:
        return []

def salvar_no_ranking(nome, tempo_str):
    ranking = carregar_ranking()
    minutos, segundos = map(int, tempo_str.split(":"))
    segundos_totais = minutos * 60 + segundos

    ranking.append({"nome": nome.upper(), "tempo": tempo_str, "segundos": segundos_totais})
    ranking = sorted(ranking, key=lambda x: x["segundos"])
    ranking = ranking[:5]

    with open("ranking.json", "w") as f:
        json.dump(ranking, f, indent=4)

def resetar_ranking_json():
    if os.path.exists("ranking.json"):
        try:
            os.remove("ranking.json")
        except:
            pass

# Classes dos objetos do jogo
class Jogador(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.image = imagem_jogador
        self.rect = self.image.get_rect()
        self.rect.centerx = LARGURA_TELA // 2
        self.rect.bottom = ALTURA_TELA - 20
        self.velocidade = 10
        self.ultimo_tiro = pygame.time.get_ticks()
        self.cooldown_tiro = 250

    def update(self):
        teclas = pygame.key.get_pressed()
        if teclas[pygame.K_LEFT] or teclas[pygame.K_a]:
            self.rect.x -= self.velocidade
        if teclas[pygame.K_RIGHT] or teclas[pygame.K_d]:
            self.rect.x += self.velocidade

        if self.rect.left < 0:
            self.rect.left = 0
        if self.rect.right > LARGURA_TELA:
            self.rect.right = LARGURA_TELA

        if teclas[pygame.K_SPACE]:
            agora = pygame.time.get_ticks()
            if agora - self.ultimo_tiro > self.cooldown_tiro:
                self.ultimo_tiro = agora
                self.atirar()

    def atirar(self):
        global tiro_duplo_ativo
        if tiro_duplo_ativo:
            tiro1 = Tiro(self.rect.left + 10, self.rect.top)
            tiro2 = Tiro(self.rect.right - 10, self.rect.top)
            grupo_tiros.add(tiro1, tiro2)
            grupo_sprites.add(tiro1, tiro2)
        else:
            tiro = Tiro(self.rect.centerx, self.rect.top)
            grupo_tiros.add(tiro)
            grupo_sprites.add(tiro)
        som_tiro.play()

class Inimigo(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        pool_de_probabilidade = [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 2, 2, 2, 2, 0]
        self.tipo = random.choice(pool_de_probabilidade)

        if self.tipo == 0:
            tamanho = (35, 35)
            self.velocidade = random.randint(3, 5)
            self.vida_meteoro = 1
            self.pontos_ao_destruir = 3
            self.image = pygame.transform.scale(imagem_pequeno_base, tamanho)
            distancia_topo = random.randint(-400, -200)
        elif self.tipo == 1:
            tamanho = (65, 65)
            self.velocidade = random.randint(2, 3)
            self.vida_meteoro = 1
            self.pontos_ao_destruir = 1
            self.image = pygame.transform.scale(imagem_medio_base, tamanho)
            distancia_topo = random.randint(-200, -50)
        else:
            tamanho = (110, 110)
            self.velocidade = random.randint(1, 2)
            self.vida_meteoro = 2
            self.pontos_ao_destruir = 5
            self.image = pygame.transform.scale(imagem_grande_base, tamanho)
            distancia_topo = random.randint(-250, -50)

        self.rect = self.image.get_rect()
        self.rect.x = random.randint(0, LARGURA_TELA - self.rect.width)
        self.rect.y = distancia_topo

    def update(self):
        self.rect.y += self.velocidade
        global vidas
        if self.rect.top > ALTURA_TELA:
            self.kill()
            repor_inimigo()
            vidas -= 1

class Chefao(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.image = pygame.transform.scale(imagem_chefao_base, (220, 120))
        self.rect = self.image.get_rect()
        self.rect.centerx = LARGURA_TELA // 2
        self.rect.y = -150
        self.velocidade_x = 4
        self.vida = 20
        self.ultimo_ataque = pygame.time.get_ticks()

    def update(self):
        if self.rect.y < 60:
            self.rect.y += 2
        else:
            self.rect.x += self.velocidade_x
            if self.rect.right >= LARGURA_TELA or self.rect.left <= 0:
                self.velocidade_x *= -1

            agora = pygame.time.get_ticks()
            if agora - self.ultimo_ataque > 1000:
                self.ultimo_ataque = agora
                laser_chefe = TiroChefao(self.rect.centerx, self.rect.bottom)
                grupo_tiros_chefao.add(laser_chefe)
                grupo_sprites.add(laser_chefe)
                som_tiro.play()

class TiroChefao(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.image = pygame.transform.scale(imagem_tiro_chefao, (15, 40))
        self.rect = self.image.get_rect()
        self.rect.centerx = x
        self.rect.top = y
        self.velocidade = 8

    def update(self):
        self.rect.y += self.velocidade
        if self.rect.top > ALTURA_TELA:
            self.kill()

class PowerUp(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.image = pygame.transform.scale(imagem_powerup_base, (40, 40))
        self.rect = self.image.get_rect()
        self.rect.centerx = LARGURA_TELA // 2
        self.rect.y = -50
        self.velocidade = 3

    def update(self):
        self.rect.y += self.velocidade
        if self.rect.top > ALTURA_TELA:
            self.kill()

class Tiro(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.image = imagem_tiro
        self.rect = self.image.get_rect()
        self.rect.centerx = x
        self.rect.bottom = y
        self.velocidade = -12

    def update(self):
        self.rect.y += self.velocidade
        if self.rect.bottom < 0:
            self.kill()

# Funcoes de controle das telas do jogo
def repor_inimigo():
    inimigo = Inimigo()
    grupo_sprites.add(inimigo)
    grupo_inimigos.add(inimigo)

def desenhar_menu():
    tela.blit(imagem_fundo_menu, (0, 0))

    y_inicial = 340
    for i, opcao in enumerate(opcoes_menu):
        if i == indice_selecionado:
            texto_formatated = f"> {opcao} <"
            cor = AMARELO
        else:
            texto_formatated = opcao
            cor = CINZA_CLARO

        render_opcao = fonte_menu.render(texto_formatated, True, cor)
        pos_x = LARGURA_TELA // 2 - render_opcao.get_width() // 2
        pos_y = y_inicial + (i * 55)
        tela.blit(render_opcao, (pos_x, pos_y))

        if i == 0 and indice_selecionado == 0:
            sub_frase = fonte_texto.render("(Pressione ENTER para começar)", True, VERDE)
            tela.blit(sub_frase, (LARGURA_TELA // 2 - sub_frase.get_width() // 2, pos_y + 32))

    instrucao_rodape = fonte_texto.render("Use as SETAS (▲/▼) para navegar e ENTER para selecionar", True, BRANCO)
    tela.blit(instrucao_rodape, (LARGURA_TELA // 2 - instrucao_rodape.get_width() // 2, ALTURA_TELA - 45))

def desenhar_controles():
    tela.fill(AZUL_REGISTRO)
    titulo = fonte_titulo.render("MANUAL DE PILOTAGEM E COMBATE", True, AMARELO)
    ctrl1 = fonte_texto.render("Setas Direcionais ou Teclas A / D -> Mover a Nave", True, BRANCO)
    ctrl2 = fonte_texto.render("Barra de Espaço -> Disparar Lasers", True, BRANCO)

    info_met1 = fonte_texto.render("Fase 1: Destrua os meteoros até alcançar 30 pontos.", True, BRANCO)
    info_peq = fonte_texto.render("- Meteoro Pequeno (Raro/Veloz): Requer 1 Tiro (Vale 3 pts)", True, VERDE)
    info_med = fonte_texto.render("- Meteoro Medium (Comum): Requer 1 Tiro (Vale 1 pt)", True, CINZA_CLARO)
    info_gra = fonte_texto.render("- Meteoro Grande (Lento): Requer 2 Tiros! (Vale 5 pts)", True, VERMELHO)
    info_met2 = fonte_texto.render("Fase 2: Colete o POWER-UP de tiro duplo e destrua o CHEFÃO no menor tempo!", True, AMARELO)

    tela.blit(titulo, (LARGURA_TELA // 2 - titulo.get_width() // 2, 60))
    tela.blit(ctrl1, (LARGURA_TELA // 2 - ctrl1.get_width() // 2, 160))
    tela.blit(ctrl2, (LARGURA_TELA // 2 - ctrl2.get_width() // 2, 200))

    tela.blit(info_met1, (LARGURA_TELA // 2 - info_met1.get_width() // 2, 280))
    tela.blit(info_peq, (LARGURA_TELA // 2 - info_peq.get_width() // 2, 320))
    tela.blit(info_med, (LARGURA_TELA // 2 - info_med.get_width() // 2, 350))
    tela.blit(info_gra, (LARGURA_TELA // 2 - info_gra.get_width() // 2, 380))

    tela.blit(info_met2, (LARGURA_TELA // 2 - info_met2.get_width() // 2, 440))

    cor_btn = AMARELO if indice_controles == 0 else CINZA_BOTÃO
    btn_voltar = fonte_menu.render("> VOLTAR AO MENU <" if indice_controles == 0 else "VOLTAR AO MENU", True, cor_btn)
    pos_y_btn = 540
    tela.blit(btn_voltar, (LARGURA_TELA // 2 - btn_voltar.get_width() // 2, pos_y_btn))

    atalho_esc = fonte_micro.render("(Ou pressione ESC)", True, CINZA_CLARO)
    tela.blit(atalho_esc, (LARGURA_TELA // 2 - atalho_esc.get_width() // 2, pos_y_btn + 35))

def desenhar_ranking():
    tela.fill(AZUL_REGISTRO)
    titulo = fonte_titulo.render("TOP 5 MELHORES TEMPOS (HALL OF FAME)", True, AMARELO)
    tela.blit(titulo, (LARGURA_TELA // 2 - titulo.get_width() // 2, 80))

    ranking = carregar_ranking()

    if len(ranking) == 0:
        texto_vazio = fonte_texto.render("Nenhum recorde registrado ainda. Seja o primeiro!", True, CINZA_CLARO)
        tela.blit(texto_vazio, (LARGURA_TELA // 2 - texto_vazio.get_width() // 2, 260))
    else:
        for i, registro in enumerate(ranking):
            linha = f"{i + 1}º   {registro['nome']}  ------------------------  {registro['tempo']}"
            render_linha = fonte_menu.render(linha, True, BRANCO)
            tela.blit(render_linha, (LARGURA_TELA // 2 - 250, 180 + (i * 45)))

    cor_btn = AMARELO if indice_ranking == 0 else CINZA_BOTÃO
    btn_voltar = fonte_menu.render("> VOLTAR AO MENU <" if indice_ranking == 0 else "VOLTAR AO MENU", True, cor_btn)
    pos_y_btn = 530
    tela.blit(btn_voltar, (LARGURA_TELA // 2 - btn_voltar.get_width() // 2, pos_y_btn))

    atalho_esc = fonte_micro.render("(Ou pressione ESC)", True, CINZA_CLARO)
    tela.blit(atalho_esc, (LARGURA_TELA // 2 - atalho_esc.get_width() // 2, pos_y_btn + 35))

def desenhar_sistema():
    tela.fill(AZUL_REGISTRO)
    titulo = fonte_titulo.render("PAINEL DE CONFIGURAÇÕES DO SISTEMA", True, AMARELO)
    tela.blit(titulo, (LARGURA_TELA // 2 - titulo.get_width() // 2, 120))

    linha1 = fonte_texto.render("Desenvolvido por Jason Ferraz", True, BRANCO)
    linha2 = fonte_texto.render("Engine: Pygame 2.6.1 | Python 3.13 | Banco de Dados: JSON", True, BRANCO)

    line1_w = linha1.get_width() // 2
    line2_w = linha2.get_width() // 2

    tela.blit(linha1, (LARGURA_TELA // 2 - line1_w, 220))
    tela.blit(linha2, (LARGURA_TELA // 2 - line2_w, 260))

    y_opcoes = 380
    for i, opcao in enumerate(opcoes_sistema):
        if i == indice_sistema:
            texto_formatado = f"> {opcao} <"
            cor = AMARELO if i == 1 else VERMELHO
        else:
            texto_formatado = opcao
            cor = CINZA_CLARO

        render_opcao = fonte_menu.render(texto_formatado, True, cor)
        pos_y_btn = y_opcoes + (i * 60)
        tela.blit(render_opcao, (LARGURA_TELA // 2 - render_opcao.get_width() // 2, pos_y_btn))

        if i == 1 and indice_sistema == 1:
            atalho_esc = fonte_micro.render("(Ou pressione ESC)", True, CINZA_CLARO)
            tela.blit(atalho_esc, (LARGURA_TELA // 2 - atalho_esc.get_width() // 2, pos_y_btn + 35))

def desenhar_popup_sair():
    caixa_largura, caixa_altura = 500, 250
    caixa_x = (LARGURA_TELA - caixa_largura) // 2
    caixa_y = (ALTURA_TELA - caixa_altura) // 2

    pygame.draw.rect(tela, COR_OVERLAY, (caixa_x, caixa_y, caixa_largura, caixa_altura), border_radius=10)
    pygame.draw.rect(tela, AMARELO, (caixa_x, caixa_y, caixa_largura, caixa_altura), 3, border_radius=10)

    pergunta = fonte_menu.render("REALMENTE DESEJA SAIR?", True, BRANCO)
    tela.blit(pergunta, (LARGURA_TELA // 2 - pergunta.get_width() // 2, caixa_y + 40))

    for i, opcao in enumerate(opcoes_sair):
        if i == indice_sair:
            texto_formatado = f"[ {opcao} ]"
            cor = AMARELO if i == 0 else VERMELHO
        else:
            texto_formatado = opcao
            cor = CINZA_CLARO

        render_opcao = fonte_menu.render(texto_formatado, True, cor)
        pos_x = caixa_x + 100 if i == 0 else caixa_x + 320
        pos_y_btn = caixa_y + 140
        tela.blit(render_opcao, (pos_x, pos_y_btn))

        if i == 0 and indice_sair == 0:
            atalho_esc = fonte_micro.render("(Ou pressione ESC para cancelar)", True, CINZA_CLARO)
            tela.blit(atalho_esc, (LARGURA_TELA // 2 - atalho_esc.get_width() // 2, pos_y_btn + 45))

def desenhar_vitoria():
    tela.fill(AZUL_REGISTRO)
    texto = fonte_titulo.render("VITÓRIA! O CHEFÃO FOI DESTRUÍDO!", True, VERDE)
    texto_tempo = fonte_menu.render(f"Seu Tempo Total de Missão: {tempo_final_formatado}", True, BRANCO)

    texto_nome = fonte_menu.render(f"Digite seu Nome: {nome_jogador_atual}_", True, AMARELO)
    texto_sub = fonte_texto.render("Pressione ENTER para confirmar e salvar no Ranking", True, CINZA_CLARO)

    tela.blit(texto, (LARGURA_TELA // 2 - texto.get_width() // 2, 150))
    tela.blit(texto_tempo, (LARGURA_TELA // 2 - texto_tempo.get_width() // 2, 280))
    tela.blit(texto_nome, (LARGURA_TELA // 2 - texto_nome.get_width() // 2, 400))
    tela.blit(texto_sub, (LARGURA_TELA // 2 - texto_sub.get_width() // 2, 520))

def desenhar_derrota():
    tela.fill(AZUL_REGISTRO)
    texto = fonte_titulo.render("GAME OVER! SUA NAVE FOI DESTRUÍDA!", True, VERMELHO)
    texto_sub = fonte_texto.render("Pressione ENTER para tentar novamente", True, BRANCO)
    tela.blit(texto, (LARGURA_TELA // 2 - texto.get_width() // 2, ALTURA_TELA // 2 - 50))
    tela.blit(texto_sub, (LARGURA_TELA // 2 - texto_sub.get_width() // 2, ALTURA_TELA // 2 + 30))

def resetar_jogo():
    global pontuacao, vidas, grupo_sprites, grupo_inimigos, grupo_tiros, grupo_tiros_chefao, grupo_powerups, jogador, chefao, chefao_ativo, tiro_duplo_ativo, tempo_inicial, nome_jogador_atual, ranking_salvo
    pontuacao = 0
    vidas = 3
    chefao_ativo = False
    tiro_duplo_ativo = False
    nome_jogador_atual = ""
    ranking_salvo = False
    tempo_inicial = pygame.time.get_ticks()

    grupo_sprites = pygame.sprite.Group()
    grupo_inimigos = pygame.sprite.Group()
    grupo_tiros = pygame.sprite.Group()
    grupo_tiros_chefao = pygame.sprite.Group()
    grupo_powerups = pygame.sprite.Group()

    jogador = Jogador()
    grupo_sprites.add(jogador)

    chefao = Chefao()

    for i in range(4):
        repor_inimigo()

# Loop principal do jogo
resetar_jogo()

while True:
    for evento in pygame.event.get():
        if evento.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

        if evento.type == pygame.KEYDOWN:
            if estado_atual in [TELA_CONTROLES, TELA_RANKING, TELA_SISTEMA] and evento.key == pygame.K_ESCAPE:
                estado_atual = MENU

            elif estado_atual == TELA_CONTROLES:
                if evento.key == pygame.K_RETURN:
                    estado_atual = MENU

            elif estado_atual == TELA_RANKING:
                if evento.key == pygame.K_RETURN:
                    estado_atual = MENU

            elif estado_atual == TELA_SISTEMA:
                if evento.key == pygame.K_UP or evento.key == pygame.K_w or evento.key == pygame.K_DOWN or evento.key == pygame.K_s:
                    if evento.key in [pygame.K_UP, pygame.K_w]:
                        indice_sistema = (indice_sistema - 1) % len(opcoes_sistema)
                    else:
                        indice_sistema = (indice_sistema + 1) % len(opcoes_sistema)
                elif evento.key == pygame.K_RETURN:
                    if indice_sistema == 0:
                        resetar_ranking_json()
                        indice_sistema = 1
                    elif indice_sistema == 1:
                        estado_atual = MENU

            elif estado_atual == CONFIRMACAO_SAIR:
                if evento.key == pygame.K_LEFT or evento.key == pygame.K_a:
                    indice_sair = 0
                elif evento.key == pygame.K_RIGHT or evento.key == pygame.K_d:
                    indice_sair = 1
                elif evento.key == pygame.K_RETURN:
                    if indice_sair == 1:
                        pygame.quit()
                        sys.exit()
                    else:
                        estado_atual = estado_anterior
                elif evento.key == pygame.K_ESCAPE:
                    estado_atual = estado_anterior

            elif estado_atual == VITORIA:
                if evento.key == pygame.K_RETURN and len(nome_jogador_atual) > 0:
                    if not ranking_salvo:
                        salvar_no_ranking(nome_jogador_atual, tempo_final_formatado)
                        ranking_salvo = True
                    pygame.mixer.music.stop()
                    estado_atual = MENU
                elif evento.key == pygame.K_BACKSPACE:
                    nome_jogador_atual = nome_jogador_atual[:-1]
                else:
                    if len(nome_jogador_atual) < 8 and evento.unicode.isalnum():
                        nome_jogador_atual += evento.unicode

            elif estado_atual == MENU:
                if evento.key == pygame.K_UP or evento.key == pygame.K_w:
                    indice_selecionado = (indice_selecionado - 1) % len(opcoes_menu)
                elif evento.key == pygame.K_DOWN or evento.key == pygame.K_s:
                    indice_selecionado = (indice_selecionado + 1) % len(opcoes_menu)
                elif evento.key == pygame.K_RETURN:
                    if indice_selecionado == 0:
                        resetar_jogo()
                        pygame.mixer.music.play(-1)
                        estado_atual = JOGANDO
                    elif indice_selecionado == 1:
                        indice_controles = 0
                        estado_atual = TELA_CONTROLES
                    elif indice_selecionado == 2:
                        indice_ranking = 0
                        estado_atual = TELA_RANKING
                    elif indice_selecionado == 3:
                        indice_sistema = 0
                        estado_atual = TELA_SISTEMA
                    elif indice_selecionado == 4:
                        estado_anterior = MENU
                        indice_sair = 0
                        estado_atual = CONFIRMACAO_SAIR
                elif evento.key == pygame.K_ESCAPE:
                    estado_anterior = MENU
                    indice_sair = 0
                    estado_atual = CONFIRMACAO_SAIR

            elif estado_atual == DERROTA and evento.key == pygame.K_RETURN:
                pygame.mixer.music.stop()
                estado_atual = MENU

    if estado_atual == JOGANDO:
        grupo_sprites.update()

        if pontuacao >= PONTOS_PARA_BOSS and not chefao_ativo and len(grupo_powerups) == 0 and not tiro_duplo_ativo:
            pwp = PowerUp()
            grupo_powerups.add(pwp)
            grupo_sprites.add(pwp)
            chefao_ativo = True
            grupo_sprites.add(chefao)

        coleta_pwp = pygame.sprite.spritecollide(jogador, grupo_powerups, True)
        if coleta_pwp:
            tiro_duplo_ativo = True

        colisoes_tiros = pygame.sprite.groupcollide(grupo_inimigos, grupo_tiros, False, True)
        for inimigo_atingido in colisoes_tiros:
            inimigo_atingido.vida_meteoro -= 1
            if inimigo_atingido.vida_meteoro <= 0:
                som_explosao.play()
                if not chefao_ativo:
                    pontuacao += inimigo_atingido.pontos_ao_destruir
                inimigo_atingido.kill()
                repor_inimigo()

        if chefao_ativo and chefao.alive():
            tiros_no_chefao = pygame.sprite.spritecollide(chefao, grupo_tiros, True)
            for tiro in tiros_no_chefao:
                chefao.vida -= 1
                if chefao.vida <= 0:
                    som_explosao.play()
                    chefao.kill()

                    tempo_total_ms = pygame.time.get_ticks() - tempo_inicial
                    total_segundos = tempo_total_ms // 1000
                    minutos = total_segundos // 60
                    segundos = total_segundos % 60
                    tempo_final_formatado = f"{minutos:02d}:{segundos:02d}"

                    estado_atual = VITORIA

        colisao_jogador = pygame.sprite.spritecollide(jogador, grupo_inimigos, True)
        if colisao_jogador:
            som_explosao.play()
            vidas -= 1
            repor_inimigo()

        dano_laser_chefao = pygame.sprite.spritecollide(jogador, grupo_tiros_chefao, True)
        if dano_laser_chefao:
            som_explosao.play()
            vidas -= 1

        if chefao_ativo and pygame.sprite.collide_rect(jogador, chefao):
            vidas = 0

        if vidas <= 0:
            estado_atual = DERROTA

    # Parte grafica e atualizacao da tela
    if estado_atual == MENU:
        desenhar_menu()
    elif estado_atual == CONFIRMACAO_SAIR:
        desenhar_menu()
        desenhar_popup_sair()
    elif estado_atual == TELA_CONTROLES:
        desenhar_controles()
    elif estado_atual == TELA_RANKING:
        desenhar_ranking()
    elif estado_atual == TELA_SISTEMA:
        desenhar_sistema()
    elif estado_atual == JOGANDO:
        tela.blit(imagem_fundo_jogo, (0, 0))
        grupo_sprites.draw(tela)

        tempo_passado_ms = pygame.time.get_ticks() - tempo_inicial
        segundos_atual = (tempo_passado_ms // 1000) % 60
        minutos_atual = (tempo_passado_ms // 1000) // 60
        texto_cronometro = fonte_placar.render(f"TEMPO: {minutos_atual:02d}:{segundos_atual:02d}", True, BRANCO)
        tela.blit(texto_cronometro, (LARGURA_TELA // 2 - 50, 50))

        if not chefao_ativo:
            texto_pontos = fonte_placar.render(f"PONTOS: {pontuacao} / {PONTOS_PARA_BOSS}", True, BRANCO)
        else:
            texto_pontos = fonte_placar.render("FASE FINAL: DESTRUA O CHEFÃO!", True, AMARELO)
            if chefao.alive():
                pygame.draw.rect(tela, VERMELHO, (LARGURA_TELA // 2 - 150, 20, 300, 15))
                pygame.draw.rect(tela, VERDE, (LARGURA_TELA // 2 - 150, 20, chefao.vida * 15, 15))

        texto_vidas = fonte_placar.render(f"VIDAS: {vidas}", True, VERMELHO if vidas == 1 else VERDE)
        tela.blit(texto_pontos, (20, 20))
        tela.blit(texto_vidas, (LARGURA_TELA - 140, 20))

    elif estado_atual == VITORIA:
        desenhar_vitoria()
    elif estado_atual == DERROTA:
        desenhar_derrota()

    pygame.display.flip()
    relogio.tick(60)