"""Tests for movement logic."""

import pytest

from src.maze.grid import Maze
from src.entities.pacman import Pacman
from src.entities.ghost import Ghost
from src.collision.detector import CollisionDetector
from src.config import Direction


def test_pacman_initialization():
    """Test that Pac-Man initializes correctly."""
    maze = Maze()
    detector = CollisionDetector(maze)
    pacman = Pacman(maze, detector)
    
    assert pacman.x >= 0
    assert pacman.y >= 0
    assert pacman.score == 0
    assert pacman.direction == Direction.NONE


def test_pacman_direction_change():
    """Test Pac-Man direction changes."""
    maze = Maze()
    detector = CollisionDetector(maze)
    pacman = Pacman(maze, detector)
    
    # Set direction
    pacman.set_direction(Direction.RIGHT)
    assert pacman.next_direction == Direction.RIGHT


def test_pacman_scoring():
    """Test Pac-Man scoring system."""
    maze = Maze()
    detector = CollisionDetector(maze)
    pacman = Pacman(maze, detector)
    
    initial_score = pacman.get_score()
    pacman.add_score(10)
    
    assert pacman.get_score() == initial_score + 10


def test_ghost_initialization():
    """Test that Ghost initializes correctly."""
    maze = Maze()
    detector = CollisionDetector(maze)
    
    ghost = Ghost(maze, detector, (255, 0, 0), (1, 1))
    
    assert ghost.x >= 0
    assert ghost.y >= 0
    assert ghost.color == (255, 0, 0)


def test_ghost_direction_change():
    """Test Ghost direction changes."""
    maze = Maze()
    detector = CollisionDetector(maze)
    ghost = Ghost(maze, detector, (255, 0, 0), (1, 1))
    
    # Ghost should have a direction after initialization
    assert ghost.direction != Direction.NONE


def test_entity_grid_position():
    """Test entity grid position calculation."""
    maze = Maze()
    detector = CollisionDetector(maze)
    pacman = Pacman(maze, detector)
    
    # Set position to known pixel coordinates
    pacman.set_position(60, 90)
    grid_x, grid_y = pacman.get_grid_position()
    
    assert grid_x == 2
    assert grid_y == 3


def test_pacman_reset():
    """Test Pac-Man reset functionality."""
    maze = Maze()
    detector = CollisionDetector(maze)
    pacman = Pacman(maze, detector)
    
    # Move Pac-Man
    pacman.set_position(100, 100)
    pacman.set_direction(Direction.RIGHT)
    pacman.add_score(50)
    
    # Reset
    pacman.reset(maze)
    
    # Should be back at spawn
    spawn_x, spawn_y = maze.get_spawn_position()
    pixel_x, pixel_y = maze.grid_to_pixel(spawn_x, spawn_y)
    
    assert pacman.x == pixel_x
    assert pacman.y == pixel_y
    assert pacman.direction == Direction.NONE
    assert pacman.score == 0


def test_ghost_reset():
    """Test Ghost reset functionality."""
    maze = Maze()
    detector = CollisionDetector(maze)
    ghost = Ghost(maze, detector, (255, 0, 0), (1, 1))
    
    # Move ghost
    ghost.set_position(100, 100)
    ghost.direction = Direction.RIGHT
    
    # Reset
    ghost.reset(maze)
    
    # Should be back at spawn
    pixel_x, pixel_y = maze.grid_to_pixel(1, 1)
    assert ghost.x == pixel_x
    assert ghost.y == pixel_y
