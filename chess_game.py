# hotseat_chess_interactive.py
import pygame
import chess
import sys

# --- Pygame Configuration ---
# We add an offset to the height for the top status bar
BOARD_OFFSET_Y = 50
WIDTH, HEIGHT = 640, 640 + BOARD_OFFSET_Y
SQUARE_SIZE = 640 // 8
FPS = 60
FONT_SIZE = 30

# --- Colors ---
LIGHT_SQUARE = (240, 217, 181)
DARK_SQUARE = (181, 136, 99)
HIGHLIGHT_COLOR = (100, 255, 100, 128)  # Semi-transparent green for selected piece
LEGAL_MOVE_HIGHLIGHT_COLOR = (0, 200, 0, 100) # Green circles for legal moves
CHECK_HIGHLIGHT_COLOR = (255, 0, 0, 150) # Semi-transparent red for king in check
GAME_OVER_BG = (0, 0, 0, 180) # Dark overlay for game over screen

# --- Game Assets ---
piece_images = {}

def load_images():
    """
    Loads all chess piece images from the 'images' folder.
    """
    pieces_map = {
        'P': 'white_pawn', 'R': 'white_rook', 'N': 'white_knight',
        'B': 'white_bishop', 'Q': 'white_queen', 'K': 'white_king',
        'p': 'black_pawn', 'r': 'black_rook', 'n': 'black_knight',
        'b': 'black_bishop', 'q': 'black_queen', 'k': 'black_king'
    }
    for symbol, name in pieces_map.items():
        try:
            image = pygame.image.load(f'images/{name}.png').convert_alpha()
            piece_images[symbol] = pygame.transform.scale(image, (SQUARE_SIZE, SQUARE_SIZE))
        except pygame.error:
            print(f"ERROR: Could not load image 'images/{name}.png'.")
            print("Please ensure the 'images' folder exists and contains all 12 required chess piece images.")
            sys.exit(1)

def draw_board(win):
    """Draws the chessboard squares."""
    for row in range(8):
        for col in range(8):
            color = LIGHT_SQUARE if (row + col) % 2 == 0 else DARK_SQUARE
            pygame.draw.rect(win, color, (col * SQUARE_SIZE, row * SQUARE_SIZE + BOARD_OFFSET_Y, SQUARE_SIZE, SQUARE_SIZE))

def draw_pieces(win, board):
    """Draws the pieces on the board based on the board state."""
    for row in range(8):
        for col in range(8):
            square = chess.square(col, 7 - row)
            piece = board.piece_at(square)
            if piece:
                win.blit(piece_images[piece.symbol()], (col * SQUARE_SIZE, row * SQUARE_SIZE + BOARD_OFFSET_Y))

def draw_highlights_and_moves(win, board, selected_square):
    """Highlights the selected square, legal moves, and the king if in check."""
    # Highlight king in check
    if board.is_check():
        king_square = board.king(board.turn)
        col = chess.square_file(king_square)
        row = 7 - chess.square_rank(king_square)
        s = pygame.Surface((SQUARE_SIZE, SQUARE_SIZE), pygame.SRCALPHA)
        s.fill(CHECK_HIGHLIGHT_COLOR)
        win.blit(s, (col * SQUARE_SIZE, row * SQUARE_SIZE + BOARD_OFFSET_Y))
        
    # Highlight selected piece and its legal moves
    if selected_square is not None:
        col = chess.square_file(selected_square)
        row = 7 - chess.square_rank(selected_square)
        s = pygame.Surface((SQUARE_SIZE, SQUARE_SIZE), pygame.SRCALPHA)
        s.fill(HIGHLIGHT_COLOR)
        win.blit(s, (col * SQUARE_SIZE, row * SQUARE_SIZE + BOARD_OFFSET_Y))
        
        # Highlight legal moves
        for move in board.legal_moves:
            if move.from_square == selected_square:
                to_col = chess.square_file(move.to_square)
                to_row = 7 - chess.square_rank(move.to_square)
                center_x = to_col * SQUARE_SIZE + SQUARE_SIZE // 2
                center_y = to_row * SQUARE_SIZE + SQUARE_SIZE // 2 + BOARD_OFFSET_Y
                pygame.draw.circle(win, LEGAL_MOVE_HIGHLIGHT_COLOR, (center_x, center_y), SQUARE_SIZE // 6)


def get_square_from_mouse(pos):
    """Converts mouse pixel coordinates to a chess square index (0-63)."""
    x, y = pos
    if y < BOARD_OFFSET_Y: return None # Click was in the status bar
    
    col = x // SQUARE_SIZE
    row = 7 - ((y - BOARD_OFFSET_Y) // SQUARE_SIZE)
    return chess.square(col, row)

def draw_status_bar(win, text):
    """Draws the status message at the top of the screen."""
    pygame.draw.rect(win, (40, 40, 40), (0, 0, WIDTH, BOARD_OFFSET_Y))
    font = pygame.font.SysFont(None, FONT_SIZE)
    text_surface = font.render(text, True, (255, 255, 255))
    text_rect = text_surface.get_rect(center=(WIDTH // 2, BOARD_OFFSET_Y // 2))
    win.blit(text_surface, text_rect)

def draw_game_over_screen(win, message):
    """Draws a screen overlay when the game is over."""
    # Semi-transparent overlay
    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill(GAME_OVER_BG)
    win.blit(overlay, (0,0))
    
    # Game Over Message
    font = pygame.font.SysFont(None, 60)
    text_surface = font.render(message, True, (255, 255, 255))
    text_rect = text_surface.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 50))
    win.blit(text_surface, text_rect)

    # "Play Again" Button
    button_font = pygame.font.SysFont(None, 40)
    button_text = button_font.render("Play Again", True, (0, 0, 0))
    button_rect = pygame.Rect(WIDTH // 2 - 100, HEIGHT // 2 + 20, 200, 50)
    pygame.draw.rect(win, (200, 200, 200), button_rect)
    pygame.draw.rect(win, (0, 0, 0), button_rect, 2) # Border
    text_pos = button_text.get_rect(center=button_rect.center)
    win.blit(button_text, text_pos)
    return button_rect # Return the rect to check for clicks

def main():
    """Main game loop for the hot-seat chess game."""
    pygame.init()
    win = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Hot-Seat Chess")
    clock = pygame.time.Clock()

    load_images()
    
    board = chess.Board()
    selected_square = None
    game_over = False
    status_message = "White's turn"
    game_over_message = ""
    restart_button_rect = None

    run = True
    while run:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                run = False
            
            if event.type == pygame.MOUSEBUTTONDOWN:
                pos = pygame.mouse.get_pos()
                
                if game_over and restart_button_rect and restart_button_rect.collidepoint(pos):
                    # --- Reset the game ---
                    board.reset()
                    selected_square = None
                    game_over = False
                    status_message = "White's turn"
                    game_over_message = ""
                    continue
                
                if not game_over:
                    clicked_square = get_square_from_mouse(pos)
                    if clicked_square is None: continue

                    if selected_square is None:
                        piece = board.piece_at(clicked_square)
                        if piece and piece.color == board.turn:
                            selected_square = clicked_square
                    else:
                        move = chess.Move(selected_square, clicked_square)
                        # Auto-promote to Queen for simplicity
                        if (board.piece_at(selected_square).piece_type == chess.PAWN and
                                chess.square_rank(clicked_square) in [0, 7]):
                            move.promotion = chess.QUEEN
                        
                        if move in board.legal_moves:
                            board.push(move)
                            if board.is_checkmate():
                                winner = "White" if board.turn == chess.BLACK else "Black"
                                game_over_message = f"Checkmate! {winner} wins."
                                status_message = game_over_message
                                game_over = True
                            elif board.is_stalemate() or board.is_insufficient_material() or board.is_seventyfive_moves():
                                game_over_message = "Draw!"
                                status_message = game_over_message
                                game_over = True
                            else:
                                turn_color = "White" if board.turn == chess.WHITE else "Black"
                                status_message = f"{turn_color}'s turn" + (" (Check!)" if board.is_check() else "")
                        
                        selected_square = None # Deselect after any move attempt

        # --- Drawing ---
        draw_board(win)
        draw_highlights_and_moves(win, board, selected_square)
        draw_pieces(win, board)
        draw_status_bar(win, status_message)

        if game_over:
            restart_button_rect = draw_game_over_screen(win, game_over_message)

        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()