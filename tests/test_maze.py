"""Tests for maze/grid system."""

import pytest

from src.maze.grid import Maze
from src.config import TileType


def test_maze_initialization():
    """Test that maze initializes correctly."""
    maze = Maze()
    assert maze.width > 0
    assert maze.height > 0
    assert maze.dots_remaining > 0


def test_maze_validation():
    """Test that maze validation works."""
    # Valid maze
    maze = Maze()
    assert maze is not None
    
    # Invalid maze (empty)
    with pytest.raises(ValueError):
        Maze([])


def test_get_tile():
    """Test getting tiles from maze."""
    maze = Maze()
    
    # Test wall
    assert maze.get_tile(0, 0) == TileType.WALL
    
    # Test dot or empty
    tile = maze.get_tile(1, 1)
    assert tile in [TileType.DOT, TileType.EMPTY]


def test_is_wall():
    """Test wall detection."""
    maze = Maze()
    
    # Edges should be walls
    assert maze.is_wall(0, 0)
    assert maze.is_wall(maze.width - 1, maze.height - 1)


def test_eat_dot():
    """Test eating dots."""
    maze = Maze()
    
    # Find a dot
    for y in range(maze.height):
        for x in range(maze.width):
            if maze.is_dot(x, y):
                initial_count = maze.dots_remaining
                assert maze.eat_dot(x, y) == True
                assert maze.dots_remaining == initial_count - 1
                assert not maze.is_dot(x, y)
                return
    
    pytest.fail("No dot found in maze")


def test_pixel_to_grid_conversion():
    """Test pixel to grid coordinate conversion."""
    maze = Maze()
    
    # Test conversion
    grid_x, grid_y = maze.pixel_to_grid(30, 30)
    assert grid_x == 1
    assert grid_y == 1


def test_grid_to_pixel_conversion():
    """Test grid to pixel coordinate conversion."""
    maze = Maze()
    
    # Test conversion
    pixel_x, pixel_y = maze.grid_to_pixel(2, 3)
    assert pixel_x == 60
    assert pixel_y == 90


def test_is_valid_position():
    """Test position validation."""
    maze = Maze()
    
    # Valid positions
    assert maze.is_valid_position(0, 0)
    assert maze.is_valid_position(maze.width - 1, maze.height - 1)
    
    # Invalid positions
    assert not maze.is_valid_position(-1, 0)
    assert not maze.is_valid_position(0, -1)
    assert not maze.is_valid_position(maze.width, 0)
    assert not maze.is_valid_position(0, maze.height)
