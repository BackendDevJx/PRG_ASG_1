import random
import json

# STATIC VARIABLES
LEVEL_FILE = "level1.txt"
# TODO: Save File
MAX_STEPS_PER_DAY = 20
TARGET_GP = 500

ORES = {
    'C': 'copper',
    'S': 'silver',
    'G': 'gold'
}

ORE_PIECES_RANGE = {
    'copper': (1, 5),
    'silver': (1, 3),
    'gold': (1, 2),
}

ORE_SELL_PRICE_RANGE = {
    'copper': (1, 3),
    'silver': (5, 8),
    'gold': (10, 18)
}

PICKAXE_LEVELS = {
    1: ['copper'],
    # Future proofing
}

# Player "Class"
player = {
    'name': '',
    'position': (0, 0),
    'portal_position': (0, 0),
    'pickaxe_level': 1,
    'backpack': {
        'copper': 0,
        'silver': 0,
        'gold': 0
    },
    'capacity': 10,
    'coins': 0,
    'steps_taken': 0,
    'day': 1
}

# Initiate Map "class"
mine_map = []
max_map_width = 0
max_map_height = 0

# Fog map
# boolean to store whether its fogged or not
fog_of_war = []

# Mine instance variables (variables that change while in the mines)
current_position = (0, 0)
turns_left = MAX_STEPS_PER_DAY
load = 0

# Utils
# https://www.jetbrains.com/help/pycharm/creating-documentation-comments.html

def checkBounds(x: int, y: int):
    """
    method checks if x and y are out of bounds.

    :param x: position int x to be checked
    :param y: position int y to be checked
    """

    return 0 <= y < max_map_height and 0 <= x < max_map_width

def getMineralAt(x: int, y: int):
    """
    method to get the mineral at the specified position

    :param x: position int x
    :param y: position int y

    :return: Name of ORE if exists, else None
    """

    return ORES.get(mine_map[y][x])

def canMine(mineral: str):
    """
    method to check if input variable can be mined with the player's pickaxe.

    :param mineral: String name of the mineral

    """

    return mineral in PICKAXE_LEVELS[player['pickaxe_level']]


# Map Implementation

def loadMapFromLevel():
    """
    method to load the map from the LEVEL_FILE file.
    """

    global mine_map, max_map_width, max_map_height, fog_of_war

    try:
        with open(LEVEL_FILE, 'r') as file:
            lines = file.readlines()

        # Strip trailing "\n"s and make Map list.
        cleanLines = []
        for line in lines:
            cleanLines.append(line.rstrip('\n'))
        
        # set Static variables
        # simple trick to get the largest length by creating a iterable map of the length of lines, then using the builtin max() function to find the larest
        max_map_width = max(map(len, lines))
        max_map_height = len(lines)
        
        # Create Map in mine_map List
        for line in lines:
            # i do this so we can use list * list to create the map easily.
            row = [line]
            if len(row) < max_map_width:
                row += [' '] * (max_map_width - len(row))
                mine_map.append(row)
        
        # Initialize fog of war map
        for y in range(max_map_height):
            row = [False] * max_map_width
            fog_of_war.append(row)

    except Exception as e:
        print(f"Failed to load map from {LEVEL_FILE}:\n{e}")
        # 0 is success code so we return non 0 int for any non-success error
        exit(1)

def revealNearbyFog(x: int, y: int):
    """
    method to open the fog map in a 3x3 area around the x and y coordinates.

    :param x: position int x
    :param y: position int y
    """

    for dy in range(-1, 2):
        for dx in range(-1, 2):
            newx, newy = x + dx, y + dy
            if checkBounds(newx, newy):
                fog_of_war[newy][newx] = True
    
def printMapInTown():
    """
    Prints the Map when the player is in Town Menu
    """

    print("+" + "-" * max_map_width + "+")
    for y in range(max_map_height):
        line = "|"
        for x in range(max_map_width):
            if (x, y) == (0, 0):
                line += "M"
            elif (x, y) == player['portal_position']:
                line += "P"
            elif fog_of_war[y][x]:
                c = mine_map[y][x]
                if c == ' ':
                    c = ' '
                elif c == 'T':
                    c = 'T'
                else:
                    c = c
                line += c
            else:
                line += '?'
        line += "|"
        print(line)
    print("+" + "-" * max_map_width + "+")

def printViewportMap(x: int, y: int):
    """
    prints the viewport centering from the x and y parameters

    :param x: center position int x
    :param y: center position int y
    """

    print("+---+")
    for dy in range(-1, 2):
        line = "|"
        for dx in range(-1, 2):
            newx, newy = x + dx, y + dy
            if not checkBounds(newx, newy):
                line += "#" # Walls
            else:
                if (newx, newy) == (x, y):
                    line += "M" # Player position
                else:
                    if (newx, newy) == player['portal_position']:
                        line += 'P' # Portal position
                    else:
                        c = mine_map[newy][newx]
                        if c == ' ' or c == 'T':
                            line += ' '
                        else:
                            # ORES
                            line += c
        line += "|"
        print(line)
    print("+---+")

