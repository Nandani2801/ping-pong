import pygame
from .paddle import Paddle
from .ball import Ball
import os 

# Game Engine

WHITE = (255, 255, 255)

# --- Task 4: Updated Sound Paths to 'assets/' Folder ---
PADDLE_SOUND_PATH = "assets/paddle_hit.wav"
WALL_SOUND_PATH = "assets/wall_bounce.wav"
SCORE_SOUND_PATH = "assets/score.wav"

class GameEngine:
    def __init__(self, width, height):
        self.width = width
        self.height = height
        self.paddle_width = 10
        self.paddle_height = 100

        self.player = Paddle(10, height // 2 - 50, self.paddle_width, self.paddle_height)
        self.ai = Paddle(width - 20, height // 2 - 50, self.paddle_width, self.paddle_height)
        self.ball = Ball(width // 2, height // 2, 7, 7, width, height)

        self.player_score = 0
        self.ai_score = 0
        self.font = pygame.font.SysFont("Arial", 30)
        
        # --- Task 2 & 3: Game State ---
        self.winning_score = 5 # Default best-of-5
        self.game_over = False
        self.winner = None

        # --- Task 4: Sound Feedback ---
        pygame.mixer.init()
        self.load_sounds()

    def load_sounds(self):
        """Loads sound files, handling potential errors."""
        try:
            self.sound_paddle_hit = pygame.mixer.Sound(PADDLE_SOUND_PATH) 
            self.sound_wall_bounce = pygame.mixer.Sound(WALL_SOUND_PATH)
            self.sound_score = pygame.mixer.Sound(SCORE_SOUND_PATH)
        except pygame.error as e:
            # Prints error if files are missing, but continues execution.
            print(f"Error loading sound files: {e}. Sounds disabled.")
            self.sound_paddle_hit = self.sound_wall_bounce = self.sound_score = None

    def reset_game(self, new_winning_score):
        """Task 3: Resets scores, sets new winning limit, and resets game state."""
        self.player_score = 0
        self.ai_score = 0
        self.winning_score = new_winning_score
        self.game_over = False
        self.winner = None
        self.ball.reset()
        # Reset paddles to center
        self.player.y = self.height // 2 - self.paddle_height // 2 
        self.ai.y = self.height // 2 - self.paddle_height // 2

    def handle_input(self):
        keys = pygame.key.get_pressed()
        
        if self.game_over:
            # Task 3: Replay Options Input
            if keys[pygame.K_3]:
                self.reset_game(new_winning_score=3)
            elif keys[pygame.K_5]:
                self.reset_game(new_winning_score=5)
            elif keys[pygame.K_7]:
                self.reset_game(new_winning_score=7)
        
        elif not self.game_over:
            # Player movement
            if keys[pygame.K_w]:
                self.player.move(-10, self.height)
            if keys[pygame.K_s]:
                self.player.move(10, self.height)

    def update(self):
        if self.game_over:
            return 

        # Task 4: Check for Wall Bounce (Top/Bottom) Sound
        if self.ball.check_wall_collision() and self.sound_wall_bounce:
            self.sound_wall_bounce.play()

        self.ball.move()

        # Task 1 & 4: Check for Paddle Collision Sound
        if self.ball.check_paddle_collision(self.player, self.ai) and self.sound_paddle_hit:
            self.sound_paddle_hit.play()

        # Check for scoring (left/right walls)
        score_occurred = False
        if self.ball.x <= 0:
            self.ai_score += 1
            self.ball.reset()
            score_occurred = True
        elif self.ball.x >= self.width:
            self.player_score += 1
            self.ball.reset()
            score_occurred = True

        # Task 4: Score sound
        if score_occurred and self.sound_score:
            self.sound_score.play()

        # Task 2: Check Game Over Condition
        if self.player_score >= self.winning_score:
            self.game_over = True
            self.winner = "Player"
        elif self.ai_score >= self.winning_score:
            self.game_over = True
            self.winner = "AI"

        self.ai.auto_track(self.ball, self.height)

    def render(self, screen):
        # Draw paddles and ball
        pygame.draw.rect(screen, WHITE, self.player.rect())
        pygame.draw.rect(screen, WHITE, self.ai.rect())
        pygame.draw.ellipse(screen, WHITE, self.ball.rect())
        pygame.draw.aaline(screen, WHITE, (self.width//2, 0), (self.width//2, self.height))

        # Draw score
        player_text = self.font.render(str(self.player_score), True, WHITE)
        ai_text = self.font.render(str(self.ai_score), True, WHITE)
        screen.blit(player_text, (self.width//4, 20))
        screen.blit(ai_text, (self.width * 3//4, 20))

        # Task 2 & 3: Game Over Screen
        if self.game_over:
            # Draw game over message
            win_text = self.font.render(f"GAME OVER! {self.winner} Wins!", True, WHITE)
            text_rect = win_text.get_rect(center=(self.width // 2, self.height // 2 - 50))
            screen.blit(win_text, text_rect)

            # Draw replay options
            options_text = self.font.render("Press 3, 5, or 7 for Best-of-N, or ESC to Exit", True, WHITE)
            options_rect = options_text.get_rect(center=(self.width // 2, self.height // 2 + 10))
            screen.blit(options_text, options_rect)
            
            current_target = self.font.render(f"Current Target: {self.winning_score}", True, WHITE)
            target_rect = current_target.get_rect(center=(self.width // 2, self.height // 2 + 50))
            screen.blit(current_target, target_rect)