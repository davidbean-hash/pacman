"""Maze and grid system for Pac-Man game."""

from typing import List, Tuple, Optional

import pygame

from src.config import TileType, TILE_SIZE, MAZE_LAYOUT, BLUE, WHITE
from src.utils.logger import logger


class Maze:
    """Represents the game maze with walls and dots."""
    
    def __init__(self, layout: Optional[List[List[int]]] = None):
        """Initialize maze.
        
        Args:
            layout: Optional 2D array representing maze layout. If None, uses default.
        """
        self.layout = layout if layout is not None else MAZE_LAYOUT
        self.height = len(self.layout)
        self.width = len(self.layout[0]) if self.height > 0 else 0
        self.dots_remaining = 0
        self._validate_maze()
        self._count_dots()
        logger.info(f"Maze initialized: {self.width}x{self.height}, {self.dots_remaining} dots")
    
    def _validate_maze(self) -> None:
        """Validate maze layout.
        
        Raises:
            ValueError: If maze layout is invalid
        """
        if not self.layout:
            raise ValueError("Maze layout cannot be empty")
        
        # Check that all rows have the same width
        expected_width = len(self.layout[0])
        for i, row in enumerate(self.layout):
            if len(row) != expected_width:
                raise ValueError(f"Row {i} has length {len(row)}, expected {expected_width}")
            
            # Check that all values are valid tile types
            for j, tile in enumerate(row):
                if tile not in [t.value for t in TileType]:
                    raise ValueError(f"Invalid tile type {tile} at position ({i}, {j})")
        
        # Check that maze is enclosed by walls
        for j in range(self.width):
            if self.layout[0][j] != TileType.WALL.value:
                raise ValueError(f"Maze not enclosed: top row at column {j} is not a wall")
            if self.layout[self.height - 1][j] != TileType.WALL.value:
                raise ValueError(f"Maze not enclosed: bottom row at column {j} is not a wall")
        
        for i in range(self.height):
            if self.layout[i][0] != TileType.WALL.value:
                raise ValueError(f"Maze not enclosed: left column at row {i} is not a wall")
            if self.layout[i][self.width - 1] != TileType.WALL.value:
                raise ValueError(f"Maze not enclosed: right column at row {i} is not a wall")
        
        logger.info("Maze validation passed")
    
    def _count_dots(self) -> None:
        """Count remaining dots in maze."""
        self.dots_remaining = 0
        for row in self.layout:
            for tile in row:
                if tile == TileType.DOT.value:
                    self.dots_remaining += 1
    
    def get_tile(self, grid_x: int, grid_y: int) -> TileType:
        """Get tile type at grid position.
        
        Args:
            grid_x: Grid X coordinate
            grid_y: Grid Y coordinate
            
        Returns:
            TileType at position
        """
        if not self.is_valid_position(grid_x, grid_y):
            return TileType.WALL
        
        return TileType(self.layout[grid_y][grid_x])
    
    def set_tile(self, grid_x: int, grid_y: int, tile_type: TileType) -> None:
        """Set tile type at grid position.
        
        Args:
            grid_x: Grid X coordinate
            grid_y: Grid Y coordinate
            tile_type: Tile type to set
        """
        if self.is_valid_position(grid_x, grid_y):
            self.layout[grid_y][grid_x] = tile_type.value
            if tile_type == TileType.DOT:
                self.dots_remaining += 1
            elif tile_type == TileType.EMPTY:
                self.dots_remaining -= 1
    
    def is_valid_position(self, grid_x: int, grid_y: int) -> bool:
        """Check if grid position is valid.
        
        Args:
            grid_x: Grid X coordinate
            grid_y: Grid Y coordinate
            
        Returns:
            True if position is within bounds
        """
        return 0 <= grid_x < self.width and 0 <= grid_y < self.height
    
    def is_wall(self, grid_x: int, grid_y: int) -> bool:
        """Check if tile at position is a wall.
        
        Args:
            grid_x: Grid X coordinate
            grid_y: Grid Y coordinate
            
        Returns:
            True if tile is a wall
        """
        return self.get_tile(grid_x, grid_y) == TileType.WALL
    
    def is_dot(self, grid_x: int, grid_y: int) -> bool:
        """Check if tile at position has a dot.
        
        Args:
            grid_x: Grid X coordinate
            grid_y: Grid Y coordinate
            
        Returns:
            True if tile has a dot
        """
        return self.get_tile(grid_x, grid_y) == TileType.DOT
    
    def eat_dot(self, grid_x: int, grid_y: int) -> bool:
        """Eat dot at position if present.
        
        Args:
            grid_x: Grid X coordinate
            grid_y: Grid Y coordinate
            
        Returns:
            True if dot was eaten
        """
        if self.is_dot(grid_x, grid_y):
            self.set_tile(grid_x, grid_y, TileType.EMPTY)
            logger.debug(f"Ate dot at ({grid_x}, {grid_y})")
            return True
        return False
    
    def has_dots_remaining(self) -> bool:
        """Check if any dots remain in maze.
        
        Returns:
            True if dots remain
        """
        return self.dots_remaining > 0
    
    def draw(self, surface: pygame.Surface) -> None:
        """Draw maze to surface.
        
        Args:
            surface: Pygame surface to draw on
        """
        for grid_y in range(self.height):
            for grid_x in range(self.width):
                tile = self.get_tile(grid_x, grid_y)
                rect = pygame.Rect(
                    grid_x * TILE_SIZE,
                    grid_y * TILE_SIZE,
                    TILE_SIZE,
                    TILE_SIZE
                )
                
                if tile == TileType.WALL:
                    pygame.draw.rect(surface, BLUE, rect)
                    pygame.draw.rect(surface, (0, 0, 150), rect, 2)  # Border
                elif tile == TileType.DOT:
                    # Draw background
                    pygame.draw.rect(surface, (0, 0, 0), rect)
                    # Draw dot
                    center = rect.center
                    pygame.draw.circle(surface, WHITE, center, 3)
                else:
                    pygame.draw.rect(surface, (0, 0, 0), rect)
    
    def pixel_to_grid(self, x: float, y: float) -> Tuple[int, int]:
        """Convert pixel coordinates to grid coordinates.
        
        Args:
            x: X pixel coordinate
            y: Y pixel coordinate
            
        Returns:
            Tuple of (grid_x, grid_y)
        """
        return (int(x // TILE_SIZE), int(y // TILE_SIZE))
    
    def grid_to_pixel(self, grid_x: int, grid_y: int) -> Tuple[float, float]:
        """Convert grid coordinates to pixel coordinates.
        
        Args:
            grid_x: Grid X coordinate
            grid_y: Grid Y coordinate
            
        Returns:
            Tuple of (pixel_x, pixel_y)
        """
        return (grid_x * TILE_SIZE, grid_y * TILE_SIZE)
    
    def get_spawn_position(self) -> Tuple[int, int]:
        """Get Pac-Man spawn position (center of maze).
        
        Returns:
            Tuple of (grid_x, grid_y)
        """
        return (self.width // 2, self.height // 2)
