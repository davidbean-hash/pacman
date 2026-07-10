"""Ghost entity implementation."""

import random
from typing import Tuple

import pygame

from src.config import Direction, GHOST_SPEED, TILE_SIZE
from src.entities.base import Entity
from src.maze.grid import Maze
from src.collision.detector import CollisionDetector
from src.utils.logger import logger


class Ghost(Entity):
    """Ghost entity with basic AI."""
    
    def __init__(self, maze: Maze, collision_detector: CollisionDetector, 
                 color: Tuple[int, int, int], start_pos: Tuple[int, int]):
        """Initialize Ghost.
        
        Args:
            maze: Maze instance
            collision_detector: Collision detector instance
            color: RGB color tuple
            start_pos: Starting grid position (grid_x, grid_y)
        """
        pixel_x, pixel_y = maze.grid_to_pixel(start_pos[0], start_pos[1])
        super().__init__(pixel_x, pixel_y, color)
        self.speed = GHOST_SPEED
        self.maze = maze
        self.collision_detector = collision_detector
        self.start_pos = start_pos
        self.direction = random.choice([Direction.UP, Direction.DOWN, Direction.LEFT, Direction.RIGHT])
        logger.info(f"Ghost initialized at {start_pos} with color {color}")
    
    def update(self, dt: float) -> None:
        """Update Ghost state.
        
        Args:
            dt: Delta time in seconds
        """
        # Change direction at intersections or when hitting wall
        if self.collision_detector.is_aligned_with_grid(self):
            self._choose_direction()
        
        # Move in current direction
        if self.direction != Direction.NONE:
            if self.collision_detector.can_move_direction(self, self.direction):
                dx, dy = self.direction.value
                self.x += dx * self.speed
                self.y += dy * self.speed
            else:
                # Hit wall, choose new direction
                self.collision_detector.snap_to_grid(self)
                self._choose_direction()
    
    def draw(self, surface: pygame.Surface) -> None:
        """Draw Ghost to surface.
        
        Args:
            surface: Pygame surface to draw on
        """
        center_x, center_y = self.get_center()
        
        # Draw ghost body (semicircle top, rectangle bottom)
        # Top semicircle
        pygame.draw.circle(surface, self.color, (int(center_x), int(center_y - 2)), self.radius)
        
        # Bottom rectangle
        rect = pygame.Rect(
            center_x - self.radius,
            center_y - 2,
            self.radius * 2,
            self.radius + 2
        )
        pygame.draw.rect(surface, self.color, rect)
        
        # Eyes
        eye_offset_x = 4
        eye_offset_y = -4
        eye_radius = 3
        
        # Left eye
        pygame.draw.circle(surface, (255, 255, 255), 
                          (int(center_x - eye_offset_x), int(center_y + eye_offset_y)), 
                          eye_radius)
        # Right eye
        pygame.draw.circle(surface, (255, 255, 255), 
                          (int(center_x + eye_offset_x), int(center_y + eye_offset_y)), 
                          eye_radius)
        
        # Pupils
        pupil_radius = 1
        pupil_offset_x = 1
        if self.direction == Direction.LEFT:
            pupil_offset_x = -1
        elif self.direction == Direction.UP:
            pupil_offset_x = 0
        
        pygame.draw.circle(surface, (0, 0, 0), 
                          (int(center_x - eye_offset_x + pupil_offset_x), int(center_y + eye_offset_y)), 
                          pupil_radius)
        pygame.draw.circle(surface, (0, 0, 0), 
                          (int(center_x + eye_offset_x + pupil_offset_x), int(center_y + eye_offset_y)), 
                          pupil_radius)
    
    def _choose_direction(self) -> None:
        """Choose a new direction based on available options."""
        possible_directions = []
        
        # Check all directions except reverse (ghosts don't reverse unless stuck)
        for direction in Direction:
            if direction == Direction.NONE:
                continue
            if direction == self._get_reverse_direction():
                continue
            
            if self.collision_detector.can_move_direction(self, direction):
                possible_directions.append(direction)
        
        # If stuck, allow reverse
        if not possible_directions:
            reverse = self._get_reverse_direction()
            if self.collision_detector.can_move_direction(self, reverse):
                possible_directions.append(reverse)
        
        # Choose random direction from available
        if possible_directions:
            new_direction = random.choice(possible_directions)
            if new_direction != self.direction:
                self.direction = new_direction
                logger.debug(f"Ghost changed direction to {self.direction}")
    
    def _get_reverse_direction(self) -> Direction:
        """Get reverse of current direction.
        
        Returns:
            Reverse direction
        """
        if self.direction == Direction.UP:
            return Direction.DOWN
        elif self.direction == Direction.DOWN:
            return Direction.UP
        elif self.direction == Direction.LEFT:
            return Direction.RIGHT
        elif self.direction == Direction.RIGHT:
            return Direction.LEFT
        return Direction.NONE
    
    def reset(self, maze: Maze) -> None:
        """Reset Ghost to spawn position.
        
        Args:
            maze: Maze instance
        """
        pixel_x, pixel_y = maze.grid_to_pixel(self.start_pos[0], self.start_pos[1])
        self.set_position(pixel_x, pixel_y)
        self.direction = random.choice([Direction.UP, Direction.DOWN, Direction.LEFT, Direction.RIGHT])
        logger.info(f"Ghost reset to spawn position {self.start_pos}")
