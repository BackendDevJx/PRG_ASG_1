import random
import json
import os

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

def clearScreen():
    """
    Clears the terminal screen using the cls command.
    """
    os.system('cls')

def displayError(title: str="default title", msg: str="default message"):
    maxLength = max(len(title), len(msg))

    MAX_BAR_LENGTH = 50
    totalLen = min(maxLength + 4, MAX_BAR_LENGTH)

    title = f" {title} "
    if len(title) >= totalLen:
        border = title[:totalLen]
    else:
        remaining = totalLen - len(title)
        left = remaining // 2
        right = remaining - left
        border = "-" * left + title + "-" * right

    print(border)
    print(msg)
    print('-' * totalLen)

    response = input("Press ENTER to continue.").strip()
    if response == "":
        return

def checkBounds(x: int, y: int):
    """
    method checks if x and y are out of bounds.

    :param x: position int x to be checked
    :param y: position int y to be checked
    """

    return 0 <= y < max_map_height and 0 <= x < max_map_width

def getOreAt(x: int, y: int):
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

        # BugFix #1 - Lines not clean due to me forgetting to use the newly assigned cleanLines variable, might as well override lines with the cleaned version.
        lines = [line.rstrip('\n') for line in lines]
        
        # set Static variables
        # simple trick to get the largest length by creating a iterable map of the length of lines, then using the builtin max() function to find the larest
        max_map_width = max(map(len, lines))
        max_map_height = len(lines)
        
        # Create Map in mine_map List
        for line in lines:
            # i do this so we can use list * list to create the map easily.
            # Bugfix #1 - each character gets stored separately, so the map prints correctly character by character like i want it to
            row = list(line)
            if len(row) < max_map_width:
                row += [' '] * (max_map_width - len(row))
            mine_map.append(row)
        
        # Initialize fog of war map
        for _ in range(max_map_height):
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

# Game saving

def saveGame(save_file: str):
    """
    Saves current game state to the given file path

    :param save_file: file path
    """
    # TODO: Game Saving
    pass

def loadGame(save_file: str):
    """
    Loads game stats from the file path

    :param save_file: file path

    :return bool: True if successful
    """
    # TODO: Game Saving
    pass


# Game Func

def initializeNewGame(name: str):
    """
    Reset and initialize game state for a new game with the name parameter.

    :param name: name of the new game.
    """

    # Reset variables.
    global player, mine_map, fog_of_war, max_map_width, max_map_height
    player['name'] = name
    player['position'] = (0, 0)
    player['portal_position'] = (0, 0)
    player['pickaxe_level'] = 1
    player['backpack'] = {
        'copper':0,
        'silver':0,
        'gold':0
    }
    player['capacity'] = 10
    player['coins'] = 0
    player['steps_taken'] = 0
    player['day'] = 1
    
    # Start Game
    loadMapFromLevel()
    revealNearbyFog(0, 0)

def sellOres():
    """
    Sell all ore in backpack
    Randomly generate prices per piece within range.
    Update GP accordingly and reset backpack.

    :return list[str]: a list of strings describing sales messages.
    """
    messages = []
    total_gp_earned = 0
    for mineral, count in player['backpack'].items():
        if count > 0:
            low, high = ORE_PIECES_RANGE[mineral]
            price_per = random.randint(low, high)
            amount = price_per * count
            player['coins'] += amount
            total_gp_earned += amount
            messages.append(f"You sell {count} {mineral} ore for {amount} GP.")
            player['backpack'][mineral] = 0
    return messages

def getBackpackLoad():
    """
    Retrieve the amount of items in the backpack.

    :return int: Amount of items in the backpack
    """

    return sum(player['backpack'].values())

def upgradeBackpack():
    """
    Upgrades the backpack of the user if they have enough money.

    :return bool: True/False indicating whether it was successful.
    """

    currentBPSize = player['capacity']
    newBPSize = currentBPSize + 2
    price = currentBPSize * 2

    if player['coins'] >= price:
        player['coins'] -= price
        player['capacity'] = newBPSize
        return True
    else:
        return False
    
def printPlayerInfo():
    """
    Prints player information
    """

    print("----- Player Information -----")
    print(f"Name: {player['name']}")

    # display player position
    currPos = player['position']
    print(f"Current position: ({currPos[0]}, {currPos[1]})")

    # display player's pickaxe
    pickaxeLevel = player['pickaxe_level']
    pickaxeLevelString = PICKAXE_LEVELS.get(pickaxeLevel)[-1]
    print(f"Pickaxe level: {pickaxeLevel} ({pickaxeLevelString})")

    # Display other misc information that dont require calculation
    bpLoad = getBackpackLoad()

    # Show ores that are in backpack only if more than 1 ore.
    if bpLoad > 0:
        for ore in ['gold', 'silver', 'copper']:
            oreCount = player['backpack'][ore]
            if oreCount > 0:
                print(f"{ore.capitalize()}: {oreCount}")

    bpCap = player['capacity']
    print("------------------------------")
    print(f"Load: {bpLoad} / {bpCap}")
    print("------------------------------")
    print(f"GP: {player['coins']}")
    print(f"Steps taken: {player['steps_taken']}")
    print("------------------------------")

def openTownShopMenu():
    """
    Opens the town shop
    """

    while True:
        clearScreen()

        currCapacity = player['capacity']
        nextCapacity = currCapacity + 2
        price = currCapacity * 2
        playerBalance = player['coins']
        print("----------------------- Shop Menu -------------------------")
        print(f"(B)ackpack upgrade to carry {nextCapacity} items for {price} GP")
        print("(L)eave shop")
        print("-----------------------------------------------------------")
        print(f"GP: {player['coins']}")
        print("-----------------------------------------------------------")
        choice = input("Your choice? ").strip().lower()

        if choice == 'l':
            return
        elif choice == 'b':
            if playerBalance >= price:
                upgradeBackpack()
                print(f"Congratulations! You can now carry {nextCapacity} items!")
            else:
                displayError("Insufficient Funds", "You don't have enough GP.")
                continue
        else:
            print("Invalid choice")
            continue

# Saving/Loading Funcs

def newGame():
    clearScreen()
    name = input("Greetings, miner! What is your name? ").strip()
    initializeNewGame(name)
    print(f"Pleased to meet you, {name}. Welcome to Sundrop Town!")
    
    # Open town menu
    townMenuLoop()

def loadExistingGame():
    clearScreen()

# Ending Handlers

def handleWin():
    """
    Handler function for when the player wins.
    """
    pass

def mainGameLoop():
    while True:
        clearScreen()
        print("---------------- Welcome to Sundrop Caves! ----------------")
        print("You spent all your money to get the deed to a mine, a small")
        print("backpack, a simple pickaxe and a magical portal stone.")
        print("How quickly can you get the 500 GP you need to retire")
        print("and live happily ever after?")
        print("-----------------------------------------------------------")

        print()

        print("--- Main Menu ----")
        print("(N)ew game")
        print("(L)oad saved game")
        print("(Q)uit")
        print("------------------")

        choice = input("Your choice? ").strip().lower()
        if choice == 'n':
            newGame()
        elif choice == 'l':
            loadExistingGame()
        elif choice == 'q':
            print("Thank you for playing Sundrop Caves!")
            break
        else:
            print("Invalid choice.")
            continue
        
def townMenuLoop():
    """
    Town menu

    Auto sells ores when called
    """
    
    clearScreen()
    bpLoad = getBackpackLoad()
    if bpLoad > 0:
        messages = sellOres()
        for m in messages:
            print(m)
        print(f"You now have {player['coins']} GP!")

        if player['coins'] >= 500:
            return handleWin()
        
    while True:
        print(f"DAY {player['day']}")
        print("----- Sundrop Town -----")
        print("(B)uy stuff")
        print("See Player (I)nformation")
        print("See Mine (M)ap")
        print("Enter (E) mine")
        print("Sa(V)e game")
        print("(Q)uit to main menu")
        print("------------------------")

        choice = input("Your choice? ").strip().lower()

        if choice == 'b':
            openTownShopMenu()
        elif choice == 'i':
            clearScreen()
            printPlayerInfo()
        elif choice == 'm':
            clearScreen()
            printMapInTown()
        elif choice == 'e':
            # TODO: Enter mine
            pass
        elif choice == 'v':
            saveGame()
        elif choice == 'q':
            break
        else:
            print("Invalid choice.")
            continue

mainGameLoop()