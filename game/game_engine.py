import pygame
from .paddle import Paddle
from .ball import Ball
import os # Need this for sound file paths

# Game Engine

WHITE = (255, 255, 255)

# Assuming sounds are in a 'sounds' directory or the root directory.
# You will need to provide the actual .wav files.
PADDLE_SOUND_PATH = "paddle_hit.wav"
WALL_SOUND_PATH = "wall_bounce.wav"
SCORE_SOUND_PATH = "score.wav"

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
            # Note: You may need to adjust the path depending on where you put the .wav files
            self.sound_paddle_hit = pygame.mixer.Sound(PADDLE_SOUND_PATH) 
            self.sound_wall_bounce = pygame.mixer.Sound(WALL_SOUND_PATH)
            self.sound_score = pygame.mixer.Sound(SCORE_SOUND_PATH)
        except pygame.error as e:
            print(f"Error loading sound files: {e}. Sounds disabled.")
            self.sound_paddle_hit = self.sound_wall_bounce = self.sound_score = None

    def reset_game(self, new_winning_score):
        """Resets scores, sets new winning limit, and resets game state."""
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
            # --- Task 3: Replay Options Input ---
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
            return # Stop game logic if game is over

        # --- Task 4: Check for Wall Bounce (Top/Bottom) ---
        if self.ball.check_wall_collision() and self.sound_wall_bounce:
            self.sound_wall_bounce.play()

        self.ball.move()

        # --- Task 1 & 4: Check for Paddle Collision ---
        # NOTE: The check is done BEFORE the ball moves next, fixing high-speed passes.
        original_velocity_x = self.ball.velocity_x
        if self.ball.check_paddle_collision(self.player, self.ai) and self.sound_paddle_hit:
            if self.ball.velocity_x != original_velocity_x:
                self.sound_paddle_hit.play()

        # Check for scoring (left/right walls)
        if self.ball.x <= 0:
            self.ai_score += 1
            self.ball.reset()
            if self.sound_score: # Task 4: Score sound
                self.sound_score.play()
        elif self.ball.x >= self.width:
            self.player_score += 1
            self.ball.reset()
            if self.sound_score: # Task 4: Score sound
                self.sound_score.play()

        # --- Task 2: Check Game Over Condition ---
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

        # --- Task 2 & 3: Game Over Screen ---
        if self.game_over:
            # Draw game over message (Task 2)
            win_text = self.font.render(f"GAME OVER! {self.winner} Wins!", True, WHITE)
            text_rect = win_text.get_rect(center=(self.width // 2, self.height // 2 - 50))
            screen.blit(win_text, text_rect)

            # Draw replay options (Task 3)
            options_text = self.font.render("Press 3, 5, or 7 for Best-of-N, or ESC to Exit", True, WHITE)
            options_rect = options_text.get_rect(center=(self.width // 2, self.height // 2 + 10))
            screen.blit(options_text, options_rect)
            
            current_target = self.font.render(f"Current Target: {self.winning_score}", True, WHITE)
            target_rect = current_target.get_rect(center=(self.width // 2, self.height // 2 + 50))
            screen.blit(current_target, target_rect)