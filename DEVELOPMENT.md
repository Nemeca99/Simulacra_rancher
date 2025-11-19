# Development Guide

## Setup

```bash
# Create and activate virtual environment
py -m venv venv
.\venv\Scripts\Activate.ps1  # Windows PowerShell
# or: source venv/bin/activate  # Linux/Mac

# Install dependencies
pip install -r requirements.txt
```

## Testing

```bash
# Run all tests
pytest -v

# Run with coverage
pytest --cov=game_systems --cov-report=html

# Run specific test
pytest simulation/test_full_system_integration.py::test_loot_box_system -v

# Run tests in watch mode (requires pytest-watch)
pytest-watch
```

## Code Quality

```bash
# Format code with black
black game_systems/ simulation/ game.py

# Check code style with flake8
flake8 game_systems/ simulation/ game.py

# Type checking with mypy
mypy game_systems/ --ignore-missing-imports
```

## Debugging

```bash
# Use IPython for interactive debugging
ipython
>>> from game_systems.game_state import GameState
>>> g = GameState()
>>> # Explore interactively

# Use ipdb for breakpoint debugging
# Add this to your code:
import ipdb; ipdb.set_trace()
```

## Running Simulations

```bash
# Run the game
py game.py

# Run automation simulation
py simulation/aria_plays_simulacra.py --mode aria
```

## Useful Tools

- **pytest**: Testing framework
- **pytest-cov**: Code coverage reports
- **black**: Automatic code formatting
- **flake8**: Linting (catches bugs and style issues)
- **mypy**: Static type checking
- **ipython**: Enhanced Python REPL
- **ipdb**: Enhanced debugger
- **tqdm**: Progress bars for long operations

