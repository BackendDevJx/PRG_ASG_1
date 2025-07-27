import random
import json

# STATIC VARIABLES
MAP_FILE = "level1.txt"
SAVE_FILE = "save.json"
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

def checkPosition(x: int, y: int):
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

