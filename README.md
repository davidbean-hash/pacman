# Pac-Man

A reliable, well-architected Pac-Man game implementation in Python using Pygame.

## Features

- **Classic Pac-Man gameplay**: Navigate a maze, eat dots, avoid ghosts
- **4 Ghosts with basic AI**: Red, Pink, Cyan, and Orange ghosts with random movement
- **Game states**: Menu, Playing, Paused, Game Over, Win
- **Scoring system**: Track score with persistent high scores
- **Robust architecture**: Clean separation of concerns with modular design
- **Error handling**: Graceful failure modes and helpful error messages
- **Logging**: Comprehensive logging for debugging and monitoring
- **Unit tests**: Test coverage for core game logic

## Requirements

- Python 3.8 or higher
- Pygame 2.6.1
- Pytest 8.3.2 (for running tests)

## Installation

1. Clone or download the project:
```bash
cd pacman
```

2. Create a virtual environment (recommended):
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

## Running the Game

From the project directory:

```bash
python src/main.py
```

### Controls

- **Arrow Keys** or **WASD**: Move Pac-Man
- **P** or **ESC**: Pause/Resume game
- **R**: Restart game (after Game Over or Win)
- **Q**: Quit to menu (from Paused, Game Over, or Win)
- **ESC**: Quit game (from Menu)

## Project Structure

```
pacman/
├── src/
│   ├── __init__.py
│   ├── main.py              # Entry point
│   ├── config.py            # Constants and configuration
│   ├── game.py              # Game state manager
│   ├── entities/
│   │   ├── __init__.py
│   │   ├── base.py          # Base Entity class
│   │   ├── pacman.py        # Pac-Man implementation
│   │   └── ghost.py         # Ghost implementation
│   ├── maze/
│   │   ├── __init__.py
│   │   └── grid.py          # Maze/grid system
│   ├── collision/
│   │   ├── __init__.py
│   │   └── detector.py      # Collision detection
│   └── utils/
│       ├── __init__.py
│       └── logger.py        # Logging utilities
├── tests/
│   ├── __init__.py
│   ├── test_maze.py         # Maze tests
│   ├── test_collision.py    # Collision tests
│   └── test_movement.py     # Movement tests
├── requirements.txt
├── pytest.ini
└── README.md
```

## Running Tests

Run all tests:

```bash
pytest
```

Run specific test file:

```bash
pytest tests/test_maze.py
```

Run with verbose output:

```bash
pytest -v
```

## Configuration

Game settings can be adjusted in `src/config.py`:

- Screen size
- FPS
- Movement speeds
- Colors
- Maze layout
- Ghost configurations

## Logging

The game logs to both console and file (`pacman.log`). Log level can be changed in `src/config.py`.

## Architecture Highlights

### Separation of Concerns
- **Entities**: Base class for all game objects
- **Maze**: Grid-based maze with validation
- **Collision**: Dedicated collision detection system
- **Game**: State management and game loop

### Error Handling
- Pygame initialization validation
- Maze layout validation
- File I/O error handling for high scores
- Graceful failure modes

### Reliability Features
- Delta-time based movement (frame-independent)
- Grid alignment for turning
- Input validation
- State machine for game states
- Comprehensive logging

## Known Limitations

- Ghosts use basic random AI (not the original Pac-Man ghost behaviors)
- No power pellets or ghost house
- No fruit bonuses
- Single maze layout (hardcoded)

## Future Enhancements

- Advanced ghost AI (Blinky, Pinky, Inky, Clyde behaviors)
- Power pellets and frightened mode
- Multiple levels with different mazes
- Sound effects and music
- Graphics assets (sprites instead of geometric shapes)
- Network multiplayer

## License

This project is provided as-is for educational purposes.

## Troubleshooting

### Pygame not found
Ensure you've installed dependencies: `pip install -r requirements.txt`

### Display issues
Make sure your system supports OpenGL and has proper display drivers.

### Tests failing
Ensure you're running from the project root directory and dependencies are installed.

### Log file not created
Check file permissions in the project directory.
