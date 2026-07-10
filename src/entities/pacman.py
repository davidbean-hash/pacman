"""Pac-Man entity implementation."""

import math

import pygame

from src.config import Direction, PACMAN_SPEED, YELLOW, TILE_SIZE
from src.entities.base import Entity
from src.maze.grid import Maze
from src.collision.detector import CollisionDetector
from src.utils.logger import logger


class Pacman(Entity):
    """Pac-Man player entity."""
    
    def __init__(self, maze: Maze, collision_detector: CollisionDetector):
        """Initialize Pac-Man.
        
        Args:
            maze: Maze instance
            collision_detector: Collision detector instance
        """
        spawn_x, spawn_y = maze.get_spawn_position()
        pixel_x, pixel_y = maze.grid_to_pixel(spawn_x, spawn_y)
        
        super().__init__(pixel_x, pixel_y, YELLOW)
        self.speed = PACMAN_SPEED
        self.maze = maze
        self.collision_detector = collision_detector
        self.mouth_angle = 0
        self.mouth_opening = True
        self.score = 0
    
    def update(self, dt: float) -> None:
        """Update Pac-Man state.
        
        Args:
            dt: Delta time in seconds
        """
        # Try to change direction if queued
        if self.next_direction != Direction.NONE:
            if self._can_turn(self.next_direction):
                # Snap to grid when turning
                if self.collision_detector.is_aligned_with_grid(self):
                    self.collision_detector.snap_to_grid(self)
                self.direction = self.next_direction
                self.next_direction = Direction.NONE
                logger.debug(f"Pac-Man turned to {self.direction}")
        
        # Move in current direction
        if self.direction != Direction.NONE:
            if self.collision_detector.can_move_direction(self, self.direction):
                dx, dy = self.direction.value
                self.x += dx * self.speed
                self.y += dy * self.speed
            else:
                # Stop if hitting wall
                self.direction = Direction.NONE
        
        # Animate mouth
        self._animate_mouth(dt)
    
    def draw(self, surface: pygame.Surface) -> None:
        """Draw Pac-Man to surface.
        
        Args:
            surface: Pygame surface to draw on
        """
        center_x, center_y = self.get_center()
        
        # Calculate rotation angle based on direction
        angle = 0
        if self.direction == Direction.RIGHT:
            angle = 0
        elif self.direction == Direction.DOWN:
            angle = 90
        elif self.direction == Direction.LEFT:
            angle = 180
        elif self.direction == Direction.UP:
            angle = 270
        
        # Draw Pac-Man as a pie slice
        start_angle = self.mouth_angle + math.radians(angle)
        end_angle = (2 * math.pi - self.mouth_angle) + math.radians(angle)
        
        # Draw yellow circle with mouth
        pygame.draw.circle(surface, self.color, (int(center_x), int(center_y)), self.radius)
        
        # Draw mouth (black triangle)
        if self.mouth_angle > 0:
            mouth_points = [
                (center_x, center_y),
                (center_x + self.radius * math.cos(start_angle), 
                 center_y + self.radius * math.sin(start_angle)),
                (center_x + self.radius * math.cos(end_angle), 
                 center_y + self.radius * math.sin(end_angle))
            ]
            pygame.draw.polygon(surface, (0, 0, 0), mouth_points)
    
    def _can_turn(self, direction: Direction) -> bool:
        """Check if Pac-Man can turn in given direction.
        
        Args:
            direction: Direction to check
            
        Returns:
            True if turn is possible
        """
        # Must be aligned with grid to turn
        if not self.collision_detector.is_aligned_with_grid(self):
            return False
        
        return self.collision_detector.can_move_direction(self, direction)
    
    def _animate_mouth(self, dt: float) -> None:
        """Animate mouth opening and closing.
        
        Args:
            dt: Delta time in seconds
        """
        mouth_speed = 10.0  # Degrees per second
        
        if self.mouth_opening:
            self.mouth_angle += math.radians(mouth_speed * dt)
            if self.mouth_angle >= math.radians(45):
                self.mouth_angle = math.radians(45)
                self.mouth_opening = False
        else:
            self.mouth_angle -= math.radians(mouth_speed * dt)
            if self.mouth_angle <= math.radians(0):
                self.mouth_angle = math.radians(0)
                self.mouth_opening = True
    
    def add_score(self, points: int) -> None:
        """Add points to score.
        
        Args:
            points: Points to add
        """
        self.score += points
        logger.debug(f"Score increased by {points}, total: {self.score}")
    
    def get_score(self) -> int:
        """Get current score.
        
        Returns:
            Current score
        """
        return self.score
    
    def reset(self, maze: Maze) -> None:
        """Reset Pac-Man to spawn position.
        
        Args:
            maze: Maze instance
        """
        spawn_x, spawn_y = maze.get_spawn_position()
        pixel_x, pixel_y = maze.grid_to_pixel(spawn_x, spawn_y)
        self.set_position(pixel_x, pixel_y)
        self.direction = Direction.NONE
        self.next_direction = Direction.NONE
        self.score = 0
        logger.info("Pac-Man reset to spawn position")
