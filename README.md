# Zombie Game

A simple 2D top-down shooter built with Python and Pygame.

## About

This game is a round-based zombie shooter where the player fights enemy zombies that spawn from the screen borders. The project is designed for keyboard and Xbox controller input.

## Features

- Menu screen with round selection
- In-game green background and blue menu background
- Player starts in the center of the screen
- Enemies spawn from the borders
- 20 enemies per round
- Continuous firing with the RT trigger
- 5-second laser beam with the LT trigger
- Controller support with movement, trigger input, and vibro feedback

## Controls

### Keyboard

- Arrow keys: move
- SPACE: shoot bullets
- F11: toggle fullscreen
- ESC: return to menu

### Xbox Controller

- Left stick: move
- LT: hold to fire a 5-second laser beam
- RT: hold to shoot continuously
- Start/Back or button 7: go back to menu

## Requirements

- Python 3.11+ recommended
- Pygame

Install Pygame with:

```bash
pip install pygame
```

## Run

From the project folder, run:

```bash
python game.py
```

## GitHub Repository

This project is intended to be pushed to:

https://github.com/Aswad67-art/zombie_game

## Commit & Push

If Git is not initialized yet, run:

```bash
git init
git add .
git commit -m "Initial zombie game commit"
git branch -M main
git remote add origin https://github.com/Aswad67-art/zombie_game.git
git push -u origin main
```

If Git is already initialized, use:

```bash
git add .
git commit -m "Update zombie game"
git push
```

## Notes

The game is currently implemented as a single file: `game.py`.
If you want to improve the project, you can separate logic into modules, add sound, and implement additional rounds or enemy types.
