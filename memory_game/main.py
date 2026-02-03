import pygame
import random
import time

# Inicializa o Pygame
pygame.init()

# Tamanho da tela
SCREEN_WIDTH = 1200
SCREEN_HEIGHT = 800
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Jogo da Memória - Estados e Capitais")

# Relógio para controlar FPS
clock = pygame.time.Clock()
FPS = 60

# Fonte
font = pygame.font.SysFont(None, 22)

# Carregar imagens
back_image = pygame.image.load("assets/flagBack.png")     # verso da carta
front_image = pygame.image.load("assets/front.png")       # frente da carta (folha em branco)

# Sons
flip_sound = pygame.mixer.Sound("assets/flip.wav")
match_sound = pygame.mixer.Sound("assets/match.wav")
win_sound = pygame.mixer.Sound("assets/win.wav")

# Lista de estados e capitais
cards_data = [
    ("Acre", "Rio Branco"), ("Alagoas", "Maceió"), ("Amapá", "Macapá"),
    ("Amazonas", "Manaus"), ("Bahia", "Salvador"), ("Ceará", "Fortaleza"),
    ("Distrito Federal", "Brasília"), ("Espírito Santo", "Vitória"),
    ("Goiás", "Goiânia"), ("Maranhão", "São Luís"), ("Mato Grosso", "Cuiabá"),
    ("Mato Grosso do Sul", "Campo Grande"), ("Minas Gerais", "Belo Horizonte"),
    ("Pará", "Belém"), ("Paraíba", "João Pessoa"), ("Paraná", "Curitiba"),
    ("Pernambuco", "Recife"), ("Piauí", "Teresina"), ("Rio de Janeiro", "Rio de Janeiro"),
    ("Rio Grande do Norte", "Natal"), ("Rio Grande do Sul", "Porto Alegre"),
    ("Rondônia", "Porto Velho"), ("Roraima", "Boa Vista"),
    ("Santa Catarina", "Florianópolis"), ("São Paulo", "São Paulo"),
    ("Sergipe", "Aracaju"), ("Tocantins", "Palmas")
]

# Paleta de cores suaves para pares (ampliada)
colors = [
    (255, 204, 204),  # rosa claro
    (204, 229, 255),  # azul claro
    (204, 255, 204),  # verde claro
    (255, 255, 204),  # amarelo claro
    (255, 229, 204),  # pêssego claro
    (229, 204, 255),  # lilás claro
    (204, 255, 229),  # verde água claro
    (255, 204, 229),  # rosa médio
    (255, 153, 204),  # rosa forte
    (204, 204, 255),  # azul lavanda
    (255, 204, 153),  # laranja claro
    (204, 255, 255),  # ciano claro
    (255, 255, 229),  # amarelo pálido
    (229, 255, 204),  # verde limão claro
    (255, 204, 179),  # salmão claro
    (204, 229, 204),  # verde menta
    (255, 230, 230),  # rosa muito claro
    (230, 255, 255),  # azul gelo
]

# Configuração das cartas
ROWS = 6
COLS = 9
CARD_WIDTH = 110
CARD_HEIGHT = 70
MARGIN_Y = 100  # margem superior para o HUD

# Calcular margem X para centralizar o grid horizontalmente
total_grid_width = COLS * CARD_WIDTH + (COLS - 1) * 10
MARGIN_X = (SCREEN_WIDTH - total_grid_width) // 2

positions = []
for row in range(ROWS):
    for col in range(COLS):
        x = MARGIN_X + col * (CARD_WIDTH + 10)
        y = MARGIN_Y + row * (CARD_HEIGHT + 10)
        positions.append(pygame.Rect(x, y, CARD_WIDTH, CARD_HEIGHT))

# Função para renderizar texto quebrado em múltiplas linhas dentro da carta
def draw_text_multiline(surface, text, color, rect, font, line_spacing=2):
    words = text.split(' ')
    lines = []
    line = ""
    for word in words:
        test_line = line + word + " "
        if font.size(test_line)[0] <= rect.width - 10:  # margem interna de 5px cada lado
            line = test_line
        else:
            lines.append(line)
            line = word + " "
    lines.append(line)

    line_height = font.get_height()
    total_height = len(lines) * (line_height + line_spacing)

    y_offset = rect.y + (rect.height - total_height) // 2

    for line in lines:
        line_surf = font.render(line.strip(), True, color)
        line_rect = line_surf.get_rect(centerx=rect.x + rect.width // 2)
        line_rect.y = y_offset
        surface.blit(line_surf, line_rect)
        y_offset += line_height + line_spacing

# Função para resetar o jogo
def reset_game():
    global cards_list, card_colors, revealed, matched, first_card, second_card
    global attempts, start_time, game_over, elapsed_time, pause_time

    # Criar cartas e cores embaralhadas
    temp_cards = []
    temp_colors = []
    for i, (state, capital) in enumerate(cards_data):
        color = colors[i % len(colors)]
        temp_cards.append((state, i))
        temp_colors.append(color)
        temp_cards.append((capital, i))
        temp_colors.append(color)

    combined = list(zip(temp_cards, temp_colors))
    random.shuffle(combined)
    cards_list_new, card_colors_new = zip(*combined)

    cards_list = list(cards_list_new)
    card_colors = list(card_colors_new)

    revealed = [False] * len(cards_list)
    matched = [False] * len(cards_list)
    first_card = None
    second_card = None
    attempts = 0
    start_time = time.time()
    elapsed_time = 0
    game_over = False
    pause_time = 0

# Inicializa o jogo pela primeira vez
reset_game()

# Controle de pausa para mostrar as cartas viradas
pause_time = 0  # momento em que a pausa começou
pause_duration = 600  # duração da pausa em milissegundos

# Loop principal
running = True
while running:
    screen.fill((220, 240, 255))  # fundo

    current_time = pygame.time.get_ticks()

    # Eventos
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN:
            if game_over and event.key == pygame.K_SPACE:
                reset_game()
        elif not game_over and event.type == pygame.MOUSEBUTTONDOWN:
            # Só aceitar clique se não estiver no intervalo de pausa
            if pause_time == 0:
                for i, pos in enumerate(positions):
                    if pos.collidepoint(event.pos) and not revealed[i] and not matched[i]:
                        revealed[i] = True
                        flip_sound.play()
                        if first_card is None:
                            first_card = i
                        elif second_card is None:
                            second_card = i
                            # Inicia a pausa para mostrar as cartas
                            pause_time = current_time
                        break

    # Durante a pausa, espera o tempo definido antes de verificar pares
    if first_card is not None and second_card is not None and pause_time != 0:
        if current_time - pause_time >= pause_duration:
            _, pair1 = cards_list[first_card]
            _, pair2 = cards_list[second_card]

            if pair1 == pair2:
                matched[first_card] = True
                matched[second_card] = True
                match_sound.play()
            else:
                revealed[first_card] = False
                revealed[second_card] = False

            first_card = None
            second_card = None
            pause_time = 0
            attempts += 1

    # Desenhar cartas
    for i, pos in enumerate(positions):
        if matched[i] or revealed[i]:
            # Frente da carta (fundo colorido + texto preto)
            screen.blit(pygame.transform.scale(front_image, (CARD_WIDTH, CARD_HEIGHT)), (pos.x, pos.y))
            overlay = pygame.Surface((CARD_WIDTH, CARD_HEIGHT))
            overlay.fill(card_colors[i])
            screen.blit(overlay, (pos.x, pos.y))
            text, pair_id = cards_list[i]
            draw_text_multiline(screen, text, (0, 0, 0), pos, font)
        else:
            # Verso
            screen.blit(pygame.transform.scale(back_image, (CARD_WIDTH, CARD_HEIGHT)), (pos.x, pos.y))

    # Checar vitória
    if all(matched) and not game_over:
        game_over = True
        elapsed_time = int(time.time() - start_time)
        win_sound.play()

    # HUD
    if not game_over:
        elapsed_time = int(time.time() - start_time)
    attempts_text = font.render(f"Tentativas: {attempts}", True, (0, 0, 0))
    screen.blit(attempts_text, (20, 20))
    timer_text = font.render(f"Tempo: {elapsed_time}s", True, (0, 0, 0))
    screen.blit(timer_text, (20, 50))

    if game_over:
        win_text = font.render(f"Parabéns! Você venceu em {attempts} tentativas e {elapsed_time}s", True, (0, 100, 0))
        screen.blit(win_text, (SCREEN_WIDTH // 2 - win_text.get_width() // 2, SCREEN_HEIGHT - 40))
        restart_text = font.render("Pressione ESPAÇO para jogar novamente", True, (0, 0, 0))
        screen.blit(restart_text, (SCREEN_WIDTH // 2 - restart_text.get_width() // 2, SCREEN_HEIGHT - 70))

    pygame.display.flip()
    clock.tick(FPS)

pygame.quit()
