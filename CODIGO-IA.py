import pygame
import random
import math

# 1. INICIALIZAÇÃO E CONFIGURAÇÕES BÁSICAS
pygame.init()

# Cores
PRETO = (0, 0, 0)
BRANCO = (255, 255, 255)
VERMELHO = (255, 0, 0)
AZUL = (0, 0, 255)
AMARELO = (255, 255, 0)

# Configurações da Tela
LARGURA_TELA = 800
ALTURA_TELA = 600
tela = pygame.display.set_mode((LARGURA_TELA, ALTURA_TELA))
pygame.display.set_caption("Space Invaders Python (Corrigido)")

# Fonte para Pontuação
fonte = pygame.font.Font('freesansbold.ttf', 32)

# Variáveis de Controle
rodando = True
clock = pygame.time.Clock()


# --- FUNÇÕES AUXILIARES ---
def colisao(obj1, obj2):
    """Verifica se houve colisão entre dois objetos (usando a distância)"""
    # Usaremos a colisão de retângulo do Pygame, que é mais robusta
    return obj1.rect.colliderect(obj2.rect)


# --- CLASSES DO JOGO ---

class Player(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()

        # Cria um retângulo azul para a nave (self.image e self.rect são CONVENÇÕES)
        self.image = pygame.Surface((64, 16))
        self.image.fill(AZUL)

        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y

        self.x_change = 0
        self.speed = 5
        self.pontos = 0

    def update(self):
        # Aplica o movimento
        self.rect.x += self.x_change

        # Limites da tela
        if self.rect.x <= 0:
            self.rect.x = 0
        if self.rect.x >= LARGURA_TELA - 64:
            self.rect.x = LARGURA_TELA - 64

    def draw(self, screen):
        screen.blit(self.image, self.rect)

    def mostrar_pontos(self, screen):
        texto = fonte.render(f"Pontos: {self.pontos}", True, BRANCO)
        screen.blit(texto, (10, 10))


class Enemy(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()

        # Cria um retângulo vermelho para o inimigo
        self.image = pygame.Surface((32, 32))
        self.image.fill(VERMELHO)

        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y

        self.x_change = 2
        self.y_change = 40

    def update(self):
        self.rect.x += self.x_change

        # Lógica de "bate e volta" na borda
        if self.rect.x <= 0 or self.rect.x >= LARGURA_TELA - 32:
            self.rect.y += self.y_change  # Desce
            self.x_change *= -1  # Inverte a direção horizontal

    def draw(self, screen):
        screen.blit(self.image, self.rect)


class Bullet(pygame.sprite.Sprite):
    # Estados do tiro (melhor do que usar strings)
    PRONTO = 0
    FOGO = 1

    def __init__(self, x, y):
        super().__init__()

        # Cria um pequeno retângulo amarelo
        self.image = pygame.Surface((5, 10))
        self.image.fill(AMARELO)

        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y

        self.speed = 10
        self.state = self.PRONTO

    def fire(self, player_x, player_y):
        """Prepara e dispara o tiro, centralizado no jogador"""
        self.state = self.FOGO
        self.rect.x = player_x + 30
        self.rect.y = player_y

    def update(self):
        if self.state == self.FOGO:
            self.rect.y -= self.speed

            # Se sair da tela, volta ao estado PRONTO
            if self.rect.y < 0:
                self.state = self.PRONTO
                self.rect.x = -100  # Move para fora da área visível

    def draw(self, screen):
        screen.blit(self.image, self.rect)


# --- INICIALIZAÇÃO DE OBJETOS ---

jogador = Player(x=370, y=ALTURA_TELA - 80)
tiro = Bullet(x=-100, y=ALTURA_TELA - 80)  # Tiro começa fora da tela

# Inimigos
inimigos = []
num_inimigos = 6

for i in range(num_inimigos):
    inimigo_x = random.randint(50, LARGURA_TELA - 100)
    inimigo_y = random.randint(50, 150)
    inimigos.append(Enemy(inimigo_x, inimigo_y))

# --- GAME LOOP (O CORAÇÃO DO JOGO) ---

while rodando:
    # Controla a velocidade do jogo (FPS)
    clock.tick(60)

    # 1. EVENTOS (INPUT DO USUÁRIO)
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            rodando = False

        # Lógica de Tecla Pressionada
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_LEFT:
                jogador.x_change = -jogador.speed
            if event.key == pygame.K_RIGHT:
                jogador.x_change = jogador.speed

            if event.key == pygame.K_SPACE and tiro.state == tiro.PRONTO:
                tiro.fire(jogador.rect.x, jogador.rect.y)

        # Lógica de Tecla Solta
        if event.type == pygame.KEYUP:
            if event.key == pygame.K_LEFT or event.key == pygame.K_RIGHT:
                jogador.x_change = 0

    # 2. LÓGICA DO JOGO (UPDATE)
    jogador.update()
    tiro.update()

    # Atualiza a posição de cada inimigo e checa colisões
    for inimigo in inimigos:
        inimigo.update()

        # Checagem de Colisão (Tiro vs Inimigo)
        if tiro.state == tiro.FOGO and colisao(tiro, inimigo):
            # Reseta o tiro
            tiro.state = tiro.PRONTO
            tiro.rect.x = -100

            # Aumenta a pontuação e reposiciona o inimigo
            jogador.pontos += 1
            inimigo.rect.x = random.randint(50, LARGURA_TELA - 100)
            inimigo.rect.y = random.randint(50, 150)

        # REMOVEMOS O GAME OVER POR COLISÃO AQUI PARA EVITAR FECHAMENTO INSTANTÂNEO!
        # Você pode adicionar de volta: if colisao(jogador, inimigo): rodando = False

    # 3. DESENHO (DRAW)
    tela.fill(PRETO)

    jogador.draw(tela)

    for inimigo in inimigos:
        inimigo.draw(tela)

    if tiro.state == tiro.FOGO:
        tiro.draw(tela)

    jogador.mostrar_pontos(tela)

    # Atualiza a tela
    pygame.display.update()

# 4. FINALIZAÇÃO
pygame.quit()
