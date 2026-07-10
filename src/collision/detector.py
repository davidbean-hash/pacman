"""Collision detection system for Pac-Man game."""

from typing import Tuple, Optional

import pygame

from src.config import Direction, TILE_SIZE
from src.entities.base import Entity
from src.maze.grid import Maze
from src.utils.logger import logger


class CollisionDetector:
    """Handles collision detection for game entities."""
    
    def __init__(self, maze: Maze):
        """Initialize collision detector.
        
        Args:
            maze: Maze instance for wall collision checks
        """
        self.maze = maze
    
    def check_wall_collision(self, entity: Entity, direction: Direction) -> bool:
        """Check if entity would collide with a wall.
        
        Args:
            entity: Entity to check
            direction: Direction to check
            
        Returns:
            True if collision would occur
        """
        # Get current position
        x, y = entity.get_position()
        dx, dy = direction.value
        
        # Calculate new position
        new_x = x + dx * entity.speed
        new_y = y + dy * entity.speed
        
        # Check all four corners of the entity's bounding box
        corners = self._get_entity_corners(new_x, new_y, entity.radius)
        
        for corner_x, corner_y in corners:
            grid_x, grid_y = self.maze.pixel_to_grid(corner_x, corner_y)
            if self.maze.is_wall(grid_x, grid_y):
                return True
        
        return False
    
    def check_entity_collision(self, entity1: Entity, entity2: Entity) -> bool:
        """Check if two entities collide.
        
        Args:
            entity1: First entity
            entity2: Second entity
            
        Returns:
            True if entities collide
        """
        rect1 = entity1.get_rect()
        rect2 = entity2.get_rect()
        return rect1.colliderect(rect2)
    
    def check_dot_collision(self, entity: Entity) -> Optional[Tuple[int, int]]:
        """Check if entity collides with a dot.
        
        Args:
            entity: Entity to check
            
        Returns:
            Tuple of (grid_x, grid_y) if dot collision, None otherwise
        """
        grid_x, grid_y = entity.get_grid_position()
        
        if self.maze.is_dot(grid_x, grid_y):
            # Check if entity is close enough to center of tile
            pixel_x, pixel_y = self.maze.grid_to_pixel(grid_x, grid_y)
            center_x, center_y = entity.get_center()
            
            distance = ((center_x - (pixel_x + TILE_SIZE // 2)) ** 2 + 
                       (center_y - (pixel_y + TILE_SIZE // 2)) ** 2) ** 0.5
            
            if distance < TILE_SIZE // 2:
                return (grid_x, grid_y)
        
        return None
    
    def can_move_direction(self, entity: Entity, direction: Direction) -> bool:
        """Check if entity can move in given direction.
        
        Args:
            entity: Entity to check
            direction: Direction to check
            
        Returns:
            True if movement is possible
        """
        return not self.check_wall_collision(entity, direction)
    
    def is_aligned_with_grid(self, entity: Entity) -> bool:
        """Check if entity is aligned with grid (for turning).
        
        Args:
            entity: Entity to check
            
        Returns:
            True if entity is centered on a tile
        """
        x, y = entity.get_position()
        grid_x, grid_y = entity.get_grid_position()
        pixel_x, pixel_y = self.maze.grid_to_pixel(grid_x, grid_y)
        
        # Allow small tolerance (1 pixel for precise alignment)
        tolerance = 1.0
        return (abs(x - pixel_x) < tolerance and 
                abs(y - pixel_y) < tolerance)
    
    def snap_to_grid(self, entity: Entity) -> None:
        """Snap entity to nearest grid position.
        
        Args:
            entity: Entity to snap
        """
        grid_x, grid_y = entity.get_grid_position()
        pixel_x, pixel_y = self.maze.grid_to_pixel(grid_x, grid_y)
        entity.set_position(pixel_x, pixel_y)
    
    def _get_entity_corners(self, x: float, y: float, radius: float) -> list:
        """Get corner positions of entity bounding box.
        
        Args:
            x: X position
            y: Y position
            radius: Entity radius
            
        Returns:
            List of (x, y) tuples for corners
        """
        center_x = x + TILE_SIZE // 2
        center_y = y + TILE_SIZE // 2
        
        return [
            (center_x - radius, center_y - radius),  # Top-left
            (center_x + radius, center_y - radius),  # Top-right
            (center_x - radius, center_y + radius),  # Bottom-left
            (center_x + radius, center_y + radius),  # Bottom-right
        ]
