"""Game state management for Pac-Man."""

import json
from pathlib import Path
from typing import List, Optional

import pygame

from src.config import GameState, SCREEN_WIDTH, SCREEN_HEIGHT, FPS, BLACK, WHITE, GHOST_CONFIGS
from src.maze.grid import Maze
from src.entities.pacman import Pacman
from src.entities.ghost import Ghost
from src.collision.detector import CollisionDetector
from src.utils.logger import logger


class Game:
    """Main game class managing state and game loop."""
    
    def __init__(self):
        """Initialize game."""
        self.screen = None
        self.clock = None
        self.running = False
        self.state = GameState.MENU
        self.maze = None
        self.pacman = None
        self.ghosts: List[Ghost] = []
        self.collision_detector = None
        self.high_scores = []
        self.font = None
        
        self._init_pygame()
        self._load_high_scores()
        logger.info("Game initialized")
    
    def _init_pygame(self) -> None:
        """Initialize Pygame with error handling."""
        try:
            pygame.init()
            self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
            pygame.display.set_caption("Pac-Man")
            self.clock = pygame.time.Clock()
            self.font = pygame.font.Font(None, 36)
            logger.info("Pygame initialized successfully")
        except pygame.error as e:
            logger.error(f"Failed to initialize Pygame: {e}")
            raise
    
    def _load_high_scores(self) -> None:
        """Load high scores from file."""
        try:
            score_file = Path("high_scores.json")
            if score_file.exists():
                with open(score_file, 'r') as f:
                    self.high_scores = json.load(f)
                logger.info(f"Loaded {len(self.high_scores)} high scores")
        except (IOError, json.JSONDecodeError) as e:
            logger.warning(f"Could not load high scores: {e}")
            self.high_scores = []
    
    def _save_high_scores(self) -> None:
        """Save high scores to file."""
        try:
            score_file = Path("high_scores.json")
            with open(score_file, 'w') as f:
                json.dump(self.high_scores, f)
            logger.info("High scores saved")
        except IOError as e:
            logger.error(f"Could not save high scores: {e}")
    
    def _add_high_score(self, score: int) -> None:
        """Add score to high scores if it qualifies.
        
        Args:
            score: Score to add
        """
        self.high_scores.append(score)
        self.high_scores.sort(reverse=True)
        self.high_scores = self.high_scores[:10]  # Keep top 10
        self._save_high_scores()
    
    def new_game(self) -> None:
        """Start a new game."""
        self.maze = Maze()
        self.collision_detector = CollisionDetector(self.maze)
        self.pacman = Pacman(self.maze, self.collision_detector)
        
        self.ghosts = []
        for config in GHOST_CONFIGS:
            ghost = Ghost(
                self.maze,
                self.collision_detector,
                config["color"],
                config["start_pos"]
            )
            self.ghosts.append(ghost)
        
        self.state = GameState.PLAYING
        logger.info("New game started")
    
    def reset_game(self) -> None:
        """Reset current game."""
        if self.pacman:
            self.pacman.reset(self.maze)
        
        for ghost in self.ghosts:
            ghost.reset(self.maze)
        
        self.state = GameState.PLAYING
        logger.info("Game reset")
    
    def handle_input(self) -> None:
        """Handle user input."""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            
            elif event.type == pygame.KEYDOWN:
                if self.state == GameState.MENU:
                    if event.key == pygame.K_RETURN:
                        self.new_game()
                    elif event.key == pygame.K_ESCAPE:
                        self.running = False
                
                elif self.state == GameState.PLAYING:
                    if event.key == pygame.K_UP or event.key == pygame.K_w:
                        self.pacman.set_direction(Direction.UP)
                    elif event.key == pygame.K_DOWN or event.key == pygame.K_s:
                        self.pacman.set_direction(Direction.DOWN)
                    elif event.key == pygame.K_LEFT or event.key == pygame.K_a:
                        self.pacman.set_direction(Direction.LEFT)
                    elif event.key == pygame.K_RIGHT or event.key == pygame.K_d:
                        self.pacman.set_direction(Direction.RIGHT)
                    elif event.key == pygame.K_p or event.key == pygame.K_ESCAPE:
                        self.state = GameState.PAUSED
                
                elif self.state == GameState.PAUSED:
                    if event.key == pygame.K_p or event.key == pygame.K_ESCAPE:
                        self.state = GameState.PLAYING
                    elif event.key == pygame.K_q:
                        self.state = GameState.MENU
                
                elif self.state == GameState.GAME_OVER:
                    if event.key == pygame.K_r:
                        self.reset_game()
                    elif event.key == pygame.K_q:
                        self.state = GameState.MENU
                
                elif self.state == GameState.WIN:
                    if event.key == pygame.K_r:
                        self.reset_game()
                    elif event.key == pygame.K_q:
                        self.state = GameState.MENU
    
    def update(self, dt: float) -> None:
        """Update game state.
        
        Args:
            dt: Delta time in seconds
        """
        if self.state == GameState.PLAYING:
            # Update Pac-Man
            self.pacman.update(dt)
            
            # Check dot collision
            dot_pos = self.collision_detector.check_dot_collision(self.pacman)
            if dot_pos:
                self.maze.eat_dot(dot_pos[0], dot_pos[1])
                self.pacman.add_score(10)
                
                # Check win condition
                if not self.maze.has_dots_remaining():
                    self.state = GameState.WIN
                    self._add_high_score(self.pacman.get_score())
                    logger.info("Player won!")
            
            # Update ghosts
            for ghost in self.ghosts:
                ghost.update(dt)
                
                # Check ghost collision
                if self.collision_detector.check_entity_collision(self.pacman, ghost):
                    self.state = GameState.GAME_OVER
                    self._add_high_score(self.pacman.get_score())
                    logger.info(f"Game over! Final score: {self.pacman.get_score()}")
    
    def draw(self) -> None:
        """Draw game to screen."""
        self.screen.fill(BLACK)
        
        if self.state == GameState.MENU:
            self._draw_menu()
        elif self.state == GameState.PLAYING:
            self._draw_game()
        elif self.state == GameState.PAUSED:
            self._draw_game()
            self._draw_paused()
        elif self.state == GameState.GAME_OVER:
            self._draw_game()
            self._draw_game_over()
        elif self.state == GameState.WIN:
            self._draw_game()
            self._draw_win()
        
        pygame.display.flip()
    
    def _draw_menu(self) -> None:
        """Draw menu screen."""
        title = self.font.render("PAC-MAN", True, YELLOW)
        start_text = self.font.render("Press ENTER to Start", True, WHITE)
        quit_text = self.font.render("Press ESC to Quit", True, WHITE)
        
        title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 3))
        start_rect = start_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
        quit_rect = quit_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 50))
        
        self.screen.blit(title, title_rect)
        self.screen.blit(start_text, start_rect)
        self.screen.blit(quit_text, quit_rect)
    
    def _draw_game(self) -> None:
        """Draw game elements."""
        if self.maze:
            self.maze.draw(self.screen)
        
        if self.pacman:
            self.pacman.draw(self.screen)
        
        for ghost in self.ghosts:
            ghost.draw(self.screen)
        
        # Draw score
        score_text = self.font.render(f"Score: {self.pacman.get_score()}", True, WHITE)
        self.screen.blit(score_text, (10, 10))
    
    def _draw_paused(self) -> None:
        """Draw paused overlay."""
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(128)
        overlay.fill(BLACK)
        self.screen.blit(overlay, (0, 0))
        
        paused_text = self.font.render("PAUSED", True, WHITE)
        resume_text = self.font.render("Press P to Resume", True, WHITE)
        quit_text = self.font.render("Press Q to Quit", True, WHITE)
        
        paused_rect = paused_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 3))
        resume_rect = resume_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
        quit_rect = quit_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 50))
        
        self.screen.blit(paused_text, paused_rect)
        self.screen.blit(resume_text, resume_rect)
        self.screen.blit(quit_text, quit_rect)
    
    def _draw_game_over(self) -> None:
        """Draw game over screen."""
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(128)
        overlay.fill(BLACK)
        self.screen.blit(overlay, (0, 0))
        
        game_over_text = self.font.render("GAME OVER", True, RED)
        score_text = self.font.render(f"Final Score: {self.pacman.get_score()}", True, WHITE)
        restart_text = self.font.render("Press R to Restart", True, WHITE)
        quit_text = self.font.render("Press Q to Quit", True, WHITE)
        
        game_over_rect = game_over_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 3))
        score_rect = score_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
        restart_rect = restart_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 50))
        quit_rect = quit_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 100))
        
        self.screen.blit(game_over_text, game_over_rect)
        self.screen.blit(score_text, score_rect)
        self.screen.blit(restart_text, restart_rect)
        self.screen.blit(quit_text, quit_rect)
    
    def _draw_win(self) -> None:
        """Draw win screen."""
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(128)
        overlay.fill(BLACK)
        self.screen.blit(overlay, (0, 0))
        
        win_text = self.font.render("YOU WIN!", True, YELLOW)
        score_text = self.font.render(f"Final Score: {self.pacman.get_score()}", True, WHITE)
        restart_text = self.font.render("Press R to Restart", True, WHITE)
        quit_text = self.font.render("Press Q to Quit", True, WHITE)
        
        win_rect = win_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 3))
        score_rect = score_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
        restart_rect = restart_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 50))
        quit_rect = quit_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 100))
        
        self.screen.blit(win_text, win_rect)
        self.screen.blit(score_text, score_rect)
        self.screen.blit(restart_text, restart_rect)
        self.screen.blit(quit_text, quit_rect)
    
    def run(self) -> None:
        """Main game loop."""
        self.running = True
        logger.info("Game loop started")
        
        while self.running:
            dt = self.clock.tick(FPS) / 1000.0  # Delta time in seconds
            
            self.handle_input()
            self.update(dt)
            self.draw()
        
        pygame.quit()
        logger.info("Game loop ended")


# Import Direction for use in handle_input
from src.config import Direction
