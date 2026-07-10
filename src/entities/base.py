"""Base Entity class for all game entities."""

from abc import ABC, abstractmethod
from typing import Tuple, Optional

import pygame

from src.config import Direction, TILE_SIZE


class Entity(ABC):
    """Base class for all moving entities in the game."""
    
    def __init__(self, x: float, y: float, color: Tuple[int, int, int]):
        """Initialize entity.
        
        Args:
            x: X position in pixels
            y: Y position in pixels
            color: RGB color tuple
        """
        self.x = x
        self.y = y
        self.color = color
        self.direction = Direction.NONE
        self.next_direction = Direction.NONE
        self.speed = 0.0
        self.radius = TILE_SIZE // 2 - 2
        
    @abstractmethod
    def update(self, dt: float) -> None:
        """Update entity state.
        
        Args:
            dt: Delta time in seconds
        """
        pass
    
    @abstractmethod
    def draw(self, surface: pygame.Surface) -> None:
        """Draw entity to surface.
        
        Args:
            surface: Pygame surface to draw on
        """
        pass
    
    def get_position(self) -> Tuple[float, float]:
        """Get current position.
        
        Returns:
            Tuple of (x, y) coordinates
        """
        return (self.x, self.y)
    
    def get_grid_position(self) -> Tuple[int, int]:
        """Get current grid position.
        
        Returns:
            Tuple of (grid_x, grid_y) coordinates
        """
        return (int(self.x // TILE_SIZE), int(self.y // TILE_SIZE))
    
    def set_position(self, x: float, y: float) -> None:
        """Set position.
        
        Args:
            x: X position in pixels
            y: Y position in pixels
        """
        self.x = x
        self.y = y
    
    def set_direction(self, direction: Direction) -> None:
        """Set direction.
        
        Args:
            direction: Direction to set
        """
        self.next_direction = direction
    
    def can_turn(self, new_direction: Direction) -> bool:
        """Check if entity can turn in the given direction.
        
        Args:
            new_direction: Direction to check
            
        Returns:
            True if turn is possible
        """
        # For now, this will be implemented by subclasses with maze awareness
        return True
    
    def get_center(self) -> Tuple[float, float]:
        """Get center position of entity.
        
        Returns:
            Tuple of (center_x, center_y)
        """
        return (self.x + TILE_SIZE // 2, self.y + TILE_SIZE // 2)
    
    def get_rect(self) -> pygame.Rect:
        """Get bounding rectangle.
        
        Returns:
            Pygame Rect representing entity bounds
        """
        center = self.get_center()
        return pygame.Rect(
            center[0] - self.radius,
            center[1] - self.radius,
            self.radius * 2,
            self.radius * 2
        )
