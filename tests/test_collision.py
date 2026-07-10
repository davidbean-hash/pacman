"""Tests for collision detection system."""

import pytest

from src.maze.grid import Maze
from src.collision.detector import CollisionDetector
from src.entities.pacman import Pacman
from src.config import Direction


def test_collision_detector_initialization():
    """Test that collision detector initializes correctly."""
    maze = Maze()
    detector = CollisionDetector(maze)
    assert detector.maze is not None


def test_wall_collision():
    """Test wall collision detection."""
    maze = Maze()
    detector = CollisionDetector(maze)
    pacman = Pacman(maze, detector)
    
    # Test that wall at (0,0) blocks movement
    pacman.set_position(0, 0)
    assert detector.check_wall_collision(pacman, Direction.UP) == True
    assert detector.check_wall_collision(pacman, Direction.LEFT) == True


def test_can_move_direction():
    """Test movement direction validation."""
    maze = Maze()
    detector = CollisionDetector(maze)
    pacman = Pacman(maze, detector)
    
    # Place Pac-Man in a valid position
    spawn_x, spawn_y = maze.get_spawn_position()
    pixel_x, pixel_y = maze.grid_to_pixel(spawn_x, spawn_y)
    pacman.set_position(pixel_x, pixel_y)
    
    # Should be able to move in some direction from spawn
    can_move = False
    for direction in Direction:
        if direction != Direction.NONE:
            if detector.can_move_direction(pacman, direction):
                can_move = True
                break
    
    assert can_move, "Pac-Man should be able to move from spawn position"


def test_grid_alignment():
    """Test grid alignment detection."""
    maze = Maze()
    detector = CollisionDetector(maze)
    pacman = Pacman(maze, detector)
    
    # Place Pac-Man exactly on a grid position
    spawn_x, spawn_y = maze.get_spawn_position()
    pixel_x, pixel_y = maze.grid_to_pixel(spawn_x, spawn_y)
    pacman.set_position(pixel_x, pixel_y)
    
    # Should be aligned
    assert detector.is_aligned_with_grid(pacman)
    
    # Move slightly off-grid
    pacman.x += 1
    assert not detector.is_aligned_with_grid(pacman)


def test_snap_to_grid():
    """Test snapping to grid."""
    maze = Maze()
    detector = CollisionDetector(maze)
    pacman = Pacman(maze, detector)
    
    # Place Pac-Man off-grid
    pacman.set_position(31, 31)
    
    # Snap to grid
    detector.snap_to_grid(pacman)
    
    # Should be aligned now
    assert detector.is_aligned_with_grid(pacman)
