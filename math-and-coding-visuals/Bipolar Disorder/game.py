import curses
import random

def main(stdscr):
    # Initialize the screen
    curses.curs_set(0)
    stdscr.nodelay(1)
    stdscr.timeout(100)

    # Define the maze dimensions
    MAZE_HEIGHT = 20
    MAZE_WIDTH = 40

    # Define characters for the maze elements
    WALL = '#'
    PATH = ' '
    PLAYER_1 = 'P'
    PLAYER_2 = 'Q'
    TARGET = 'X'

    # Initialize the maze with walls
    def initialize_maze():
        maze = [[WALL for _ in range(MAZE_WIDTH)] for _ in range(MAZE_HEIGHT)]

        # Create a simple path in the maze
        for i in range(1, MAZE_HEIGHT - 1):
            for j in range(1, MAZE_WIDTH - 1):
                if random.random() > 0.3:  # Adjust density of walls
                    maze[i][j] = PATH

        # Place the players and the target
        maze[1][1] = PLAYER_1
        maze[MAZE_HEIGHT - 2][MAZE_WIDTH - 2] = PLAYER_2
        target_pos = (MAZE_HEIGHT // 2, MAZE_WIDTH // 2)
        maze[target_pos[0]][target_pos[1]] = TARGET

        return maze, (1, 1), (MAZE_HEIGHT - 2, MAZE_WIDTH - 2), target_pos

    # Draw the maze
    def draw_maze(stdscr, maze):
        for i in range(MAZE_HEIGHT):
            for j in range(MAZE_WIDTH):
                stdscr.addch(i, j, maze[i][j])
        stdscr.refresh()

    maze, player1_pos, player2_pos, target_pos = initialize_maze()

    while True:
        draw_maze(stdscr, maze)

        # Get user input for player 1 (WASD keys)
        key1 = stdscr.getch()
        new_player1_pos = list(player1_pos)
        if key1 == curses.KEY_UP:
            new_player1_pos[0] -= 1
        elif key1 == curses.KEY_DOWN:
            new_player1_pos[0] += 1
        elif key1 == curses.KEY_LEFT:
            new_player1_pos[1] -= 1
        elif key1 == curses.KEY_RIGHT:
            new_player1_pos[1] += 1

        # Simple AI for player 2: move towards the target
        if player2_pos[0] < target_pos[0] and maze[player2_pos[0] + 1][player2_pos[1]] != WALL:
            new_player2_pos = (player2_pos[0] + 1, player2_pos[1])
        elif player2_pos[0] > target_pos[0] and maze[player2_pos[0] - 1][player2_pos[1]] != WALL:
            new_player2_pos = (player2_pos[0] - 1, player2_pos[1])
        elif player2_pos[1] < target_pos[1] and maze[player2_pos[0]][player2_pos[1] + 1] != WALL:
            new_player2_pos = (player2_pos[0], player2_pos[1] + 1)
        elif player2_pos[1] > target_pos[1] and maze[player2_pos[0]][player2_pos[1] - 1] != WALL:
            new_player2_pos = (player2_pos[0], player2_pos[1] - 1)
        else:
            new_player2_pos = player2_pos

        # Check for collisions and update positions
        if maze[new_player1_pos[0]][new_player1_pos[1]] != WALL:
            maze[player1_pos[0]][player1_pos[1]] = PATH
            player1_pos = tuple(new_player1_pos)
            if maze[player1_pos[0]][player1_pos[1]] == TARGET:
                draw_maze(stdscr, maze)
                stdscr.addstr(MAZE_HEIGHT + 1, 0, "Player 1 wins!")
                stdscr.refresh()
                curses.napms(2000)
                break
            maze[player1_pos[0]][player1_pos[1]] = PLAYER_1

        if maze[new_player2_pos[0]][new_player2_pos[1]] != WALL and maze[new_player2_pos[0]][new_player2_pos[1]] != PLAYER_1:
            maze[player2_pos[0]][player2_pos[1]] = PATH
            player2_pos = new_player2_pos
            if maze[player2_pos[0]][player2_pos[1]] == TARGET:
                draw_maze(stdscr, maze)
                stdscr.addstr(MAZE_HEIGHT + 1, 0, "Player 2 wins!")
                stdscr.refresh()
                curses.napms(2000)
                break
            maze[player2_pos[0]][player2_pos[1]] = PLAYER_2

if __name__ == "__main__":
    curses.wrapper(main)
