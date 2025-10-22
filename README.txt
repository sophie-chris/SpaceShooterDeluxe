Space Shooter Deluxe

Space Shooter Deluxe is a self-contained 2D arcade-style shooting game built entirely using Python and Pygame. In the game, you pilot a small spaceship through a field of falling asteroids, shooting them down while avoiding collisions. The game is designed to be simple yet engaging, with smooth gameplay, increasing difficulty, and a scoring system that tracks your progress.



Gameplay

The player controls a spaceship that can move in all four directions across the screen. Asteroids fall from the top at random sizes and speeds, and the player can shoot bullets to destroy them. Each destroyed asteroid increases the player's score. If the spaceship collides with an asteroid, the game ends. The game also allows pausing and restarting, and it tracks high scores across sessions.



Controls

Arrow keys: Move the spaceship up, down, left, and right.

Spacebar: Shoot bullets. Holding the key allows rapid fire.

P: Pause and resume the game.

R: Restart the game after a game over.

Escape or closing the window: Exit the game.



Features

Smooth, frame-rate-independent movement for consistent gameplay.

Increasing difficulty as the player survives longer and scores more points.

Score display during gameplay.

Pause functionality with the ability to resume at any time.

Game over screen with the option to restart.

Persistent high scores saved to a local file, allowing tracking of top scores across sessions.

All visuals are generated using Pygame primitives, so no external assets are required.



Installation and Running

To run the game, Python 3.8 or later is required along with Pygame. You can install Pygame using the command:

pip install pygame


Once installed, place the space_shooter_deluxe.py file in a folder of your choice. Open a terminal or command prompt, navigate to the folder, and run:

python space_shooter_deluxe.py


The game window will open, and you can start playing immediately.




File Structure

The project consists of the following files:

space_shooter_deluxe.py: The main game script containing all game logic.

README.md: This documentation.

highscores.json: A file automatically created by the game to store the top scores.




Leaderboard System

The game records the player's score upon game over. The top five highest scores are saved and displayed on both the start menu and the game over screen. The file highscores.json is generated automatically and updated as new high scores are achieved.




Development Notes

The game is structured using Pygame's Sprite system. The main entities—player, bullet, and asteroid—are implemented as sprite classes. Collision detection is used to determine when bullets hit asteroids or the player collides with an asteroid. Asteroids are randomly generated with varying sizes and speeds. The game loop updates all sprites, checks for collisions, spawns new asteroids at timed intervals, and handles user input.




Potential Improvements

Future enhancements could include power-ups, new enemy types, sound effects, visual improvements with image assets, additional menus, or multiplayer functionality. These could be added while keeping the game self-contained or by gradually introducing external assets and libraries.




License

This project is released under the MIT License. You are free to use, modify, and distribute it, with attribution appreciated.