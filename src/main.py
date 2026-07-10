"""Main entry point for Pac-Man game."""

import sys

from src.game import Game
from src.utils.logger import logger


def main():
    """Main function."""
    try:
        game = Game()
        game.run()
    except KeyboardInterrupt:
        logger.info("Game interrupted by user")
        sys.exit(0)
    except Exception as e:
        logger.error(f"Fatal error: {e}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()
