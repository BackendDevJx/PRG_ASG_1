import random
import re
import os

# STATIC VARIABLES
LEVEL_FILE = "level1.txt"
MAX_STEPS_PER_DAY = 20
TARGET_GP = 500

SAVES_DIR = "saves"
TOP_SCORES_FILE = os.path.join(SAVES_DIR, "scores.txt")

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
    2: ['copper', 'silver'],
    3: ['copper', 'silver', 'gold']
}

PICKAXE_LEVELS_PRICE = {
    1: 0,
    2: 50,
    3: 150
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
    'viewport': 3,
    'capacity': 10,
    # why gp and what does it even mean
    'coins': 0,
    'steps_taken': 0,
    'day': 1
}

# Initiate Map "class"
original_map = []
mine_map = []
max_map_width = 0
max_map_height = 0

# Fog map
fog_of_war = []

# Current instance variables (variables that change while in the mines)
current_position = (0, 0)
turns_left = MAX_STEPS_PER_DAY

# Utils
# Documentation style
# https://www.jetbrains.com/help/pycharm/creating-documentation-comments.html

def createFolderIfNotExists():
    """
    creates "saves/" if it doesnt already exists
    """
    if not os.path.isdir(SAVES_DIR):
        os.makedirs(SAVES_DIR)

def cleanFileName(name: str):
    """
    remove any bad characters only allow a-z
    """
    return re.sub(r'[^A-Za-z0-9_\-]', '_', name)

def listSaves():
    """
    returns a sorted list of the save files that the player has.
    """
    createFolderIfNotExists()
    files = [f for f in os.listdir(SAVES_DIR) if f.endswith('.txt') and f != 'scores.txt']
    return sorted(files)

def getFullSavePath(save_name: str):
    """
    returns the full path of the save file.
    """
    return os.path.join(SAVES_DIR, save_name)

def clearScreen():
    """
    Clears the terminal screen using the cls command.

    Windows Only. Linux uses 'clear' cmd
    """
    os.system('cls')

def requireInteraction():
    """
    Prompts user interaction (ENTER) to continue.
    """
    response = input("Press ENTER to continue.").strip()
    if response == "":
        return

def displayError(title: str="default title", msg: str="default message"):
    """
    Displays a beautiful error message

    :param title: String of the title bar text
    :parm msg: String of the subtext in the error view.
    """    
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

    requireInteraction()

def checkBounds(x: int, y: int):
    """
    method checks if x and y are out of bounds.

    :param x: position int x to be checked
    :param y: position int y to be checked

    :return bool: if out of bounds or not.
    """

    return 0 <= y < max_map_height and 0 <= x < max_map_width

def getOreAt(x: int, y: int):
    """
    method to get the ore at the specified position

    :param x: position int x
    :param y: position int y

    :return: Name of ORE if exists, else None
    """

    return ORES.get(mine_map[y][x])

def removeOreAt(x: int, y: int):
    """
    method to get the ore at the specified position

    :param x: position int x
    :param y: position int y

    :return bool:
    """

    if not checkBounds(x, y):
        return False

    # set to empty space i guess
    mine_map[y][x] = ' '
    return True

def canMine(ore: str):
    """
    method to check if ore variable can be mined with the player's current pickaxe.

    :param ore: String name of the ore
    """

    return ore in PICKAXE_LEVELS[player['pickaxe_level']]

# Map Printing

def loadMapFromLevel():
    """
    method to load the original map from the LEVEL_FILE file.
    """

    global original_map, max_map_width, max_map_height, fog_of_war

    try:
        with open(LEVEL_FILE, 'r') as file:
            lines = file.readlines()

        # BugFix #1 - Lines not clean due to me forgetting to use the newly assigned cleanLines variable
        # might as well override lines with the cleaned version.
        # using rstrip only removes trailing, instead of everything like strip()
        lines = [line.rstrip('\n') for line in lines]
        
        # set Static variables
        # simple trick to get the largest length by creating a iterable map of the length of lines, then using the builtin max() function to find the larest
        max_map_width = max(map(len, lines))
        max_map_height = len(lines)
        
        # Create Map in mine_map List
        for line in lines:
            # list * list to create the map easily.

            # Bugfix #1 - each character gets stored separately, so the map
            # prints correctly character by character like i want it to
            row = list(line)
            if len(row) < max_map_width:
                row += [' '] * (max_map_width - len(row))
            original_map.append(row)

    except Exception as e:
        # 0 is success code so we return non 0 int for any non-success error
        displayError("Fatal Error", f"Failed to load map from {LEVEL_FILE}\n{e}")
        exit(1)

def revealNearbyFog(x: int, y: int):
    """
    method to open the fog map in a radius area around the x and y coordinates.

    :param radius: radius of stuff
    :param x: position int x
    :param y: position int y
    """

    radius = player['viewport']

    if radius % 2 == 0:
        exit(1)

    half = radius // 2

    for dy in range(-half, half):
        for dx in range(-half, half):
            newx, newy = x + dx, y + dy
            if checkBounds(newx, newy):
                fog_of_war[newy][newx] = True
    
def printMapInTown():
    """
    Town Menu Map (Forces the M to be at 0,0) while displaying only explored areas.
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

def printMapInMines():
    """
    Map in Mines (Forces T to be at 0,0) while displaying only explored areas with player location.
    """

    print("+" + "-" * max_map_width + "+")
    for y in range(max_map_height):
        line = "|"
        for x in range(max_map_width):
            if (x, y) == (0, 0):
                line += "T"
            elif (x, y) == player['portal_position']:
                line += "P"
            elif (x, y) == player['position']:
                line += "M"
            elif fog_of_war[y][x]:
                c = mine_map[y][x]
                line += c
            else:
                line += '?'
        line += "|"
        print(line)
    print("+" + "-" * max_map_width + "+")

def printViewportMap(radius: int, x: int, y: int):
    """
    prints the viewport centering from the x and y parameters

    :param radius: radius of viewport
    :param x: center position int x
    :param y: center position int y
    """

    if radius % 2 == 0:
        exit(1)

    half = radius // 2

    print("+" + "-" * radius + "+")
    for dy in range(-half, half+1):
        line = "|"
        for dx in range(-half, half+1):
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
    print("+" + "-" * radius + "+")

# Game saving

def saveScore(player_name, days, steps, coins):
    """
    save score to scores file
    """
    createFolderIfNotExists()
    with open(TOP_SCORES_FILE, 'a') as f:
        # name|days|steps|coins
        f.write(f"{player_name}|{days}|{steps}|{coins}\n")

def loadScores():
    """
    Load scores from each save file
    """
    createFolderIfNotExists()
    scores = []
    if not os.path.isfile(TOP_SCORES_FILE):
        return scores
    with open(TOP_SCORES_FILE, 'r') as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            parts = line.split('|')
            if len(parts) == 4:
                name, days, steps, coins = parts
                try:
                    days = int(days)
                    steps = int(steps)
                    coins = int(coins)
                    scores.append({'name': name, 'days': days, 'steps': steps, 'coins': coins})
                except:
                    pass
    return scores

def printTopScores():
    scores = loadScores()
    if not scores:
        print("No scores recorded yet.")
        return
    # Sort by days asc, steps asc, coins desc
    # uses bubble sort to sort by days, steps
    scores.sort(key=lambda x: (x['days'], x['steps'], -x['coins']))
    print("----- Top 5 Sundrop Mountain Miners -----")
    print(f"{'Rank':<5} {'Name':<15} {'Days':<5} {'Steps':<6} {'coins':<5}")
    for i, s in enumerate(scores[:5], 1):
        print(f"{i:<5} {s['name']:<15} {s['days']:<5} {s['steps']:<6} {s['coins']:<5}")
    print("------------------------------------------")

def saveGame():
    """
    Saves current game state. Prompts user which slot to save to.
    """
    createFolderIfNotExists()
    while True:
        saves = listSaves()
        print("Choose a save slot to overwrite or enter a new save name:")
        for index, s in enumerate(saves, 1):
            print(f"{index}. {s}")
        print(f"{len(saves)+1}. [NEW SAVE]")
        choice = input("Your choice (number or new name): ").strip()
        if choice.isdigit():
            i = int(choice)
            if 1 <= i <= len(saves):
                save_name = saves[i-1]
            elif i == len(saves) + 1:
                save_name = input("Enter new save name: ").strip()
                save_name = cleanFileName(save_name)
                save_name += ".txt"
            else:
                print("Invalid option.")
                continue
        else:
            save_name = cleanFileName(choice)
            save_name += ".txt"
        full_path = getFullSavePath(save_name)
        if os.path.exists(full_path):
            confirm = input(f"Save '{save_name}' exists. Overwrite? (y/n): ").strip().lower()
            if confirm != 'y':
                continue
        try:
            with open(full_path, 'w') as f:
                # Save Player
                # would have done player.keys() but i dont want some of the stuff
                # to be saved in this part of the savefile.
                for key in ('name','pickaxe_level','viewport','capacity','coins','steps_taken','day'):
                    f.write(f"{key}:{player[key]}\n")

                # Save Player position
                f.write(f"px:{player['position'][0]}\n")
                f.write(f"py:{player['position'][1]}\n")
                f.write(f"portalx:{player['portal_position'][0]}\n")
                f.write(f"portaly:{player['portal_position'][1]}\n")

                # Save bp ores
                for ore in ('copper','silver','gold'):
                    f.write(f"ore_{ore}:{player['backpack'][ore]}\n")

                for row in fog_of_war:
                    f.write(''.join(['1' if x else '0' for x in row]) + '\n')

                # separator
                f.write("MAPSTART\n")
                for row in mine_map:
                    f.write("".join(row) + "\n")
            break
        except Exception as e:
            displayError("Fatal Error", f"Unable to save Game. Game progress may be lost.")

def loadGame():
    """
    Loads game stats with a menu to prompt for which save slot to load from

    :return bool: True if successful
    """
    global player, mine_map, fog_of_war, max_map_width, max_map_height
    createFolderIfNotExists()
    saves = listSaves()
    if not saves:
        print("No saved game found.")
        requireInteraction()
        return False
    
    print("Available saves:")
    for idx, s in enumerate(saves, 1):
        print(f"{idx}. {s}")
    while True:
        choice = input("Select save to load (number): ").strip()
        if not choice.isdigit():
            print("Please enter a valid number.")
            continue
        i = int(choice)
        if 1 <= i <= len(saves):
            save_name = saves[i-1]
            break
        else:
            print("Invalid choice.")
    full_path = getFullSavePath(save_name)

    try:
        with open(full_path, 'r') as f:
            lines = f.readlines()

        pl = {}
        fog_lines = []
        map_lines = []

        state = 'player'
        for line in lines:
            line = line.rstrip('\n')
            if line == "MAPSTART":
                state = 'map'
                continue
            if state == 'player':
                if ':' in line:
                    key, val = line.split(':', 1)
                    pl[key] = val
                else:
                    fog_lines.append(line)
            elif state == 'map':
                map_lines.append(line)
            else:
                fog_lines.append(line)

        # Load player info
        player['name'] = pl['name']
        player['pickaxe_level'] = int(pl['pickaxe_level'])
        player['viewport'] = int(pl['viewport'])
        player['capacity'] = int(pl['capacity'])
        player['coins'] = int(pl['coins'])
        player['steps_taken'] = int(pl['steps_taken'])
        player['day'] = int(pl['day'])
        # Positions
        player['position'] = (int(pl['px']), int(pl['py']))
        player['portal_position'] = (int(pl['portalx']), int(pl['portaly']))
        # Backpack contents
        for ore in ('copper','silver','gold'):
            player['backpack'][ore] = int(pl[f'ore_{ore}'])

        # Map and Fog
        fog_of_war.clear()
        for line in fog_lines:
            # checks if all the lines only contain 0 or 1, to prevent bad data for the below block of code
            if all(c in {'0', '1'} for c in line):
                fog_row = [c=='1' for c in line]
                fog_of_war.append(fog_row)

        max_map_height = len(fog_of_war)
        max_map_width = len(fog_of_war[0]) if max_map_height > 0 else 0

        if map_lines:
            mine_map.clear()
            for row in map_lines:
                r = list(row)
                if len(r) < max_map_width:
                    r += [' '] * (max_map_width - len(r))
                mine_map.append(r)
            loadMapFromLevel()
        else:
            loadMapFromLevel()
            mine_map = list(map(list, original_map))  # if save map loading fails, just reset the map from level file.
        print(f"Game {save_name} loaded. Welcome back, {player['name']}!")
        requireInteraction()
        return True
    except Exception as e:
        displayError("Data loading Error", e)
        return False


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
    player['viewport'] = 3
    player['capacity'] = 10
    player['coins'] = 0
    player['steps_taken'] = 0
    player['day'] = 1
    
    # Start Game
    loadMapFromLevel()
    # initialize clean mine_map from original map
    mine_map = list(map(list, original_map))
    # init new fog map
    for _ in range(max_map_height):
        row = [False] * max_map_width
        fog_of_war.append(row)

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
    for ore, count in player['backpack'].items():
        if count > 0:
            low, high = ORE_SELL_PRICE_RANGE[ore]
            price_per = random.randint(low, high)
            amount = price_per * count
            player['coins'] += amount
            total_gp_earned += amount
            messages.append(f"You sell {count} {ore} ore for {amount} GP.")
            player['backpack'][ore] = 0
    return messages

def usePortal():
    """
    Use portal stone: place it at current position, return to town, sell ores, start new day.
    """

    player['portal_position'] = player['position']
    clearScreen()
    print("------------------------------------------------------")
    print("You place your portal stone here and zap back to town.")
    sell_messages = sellOres()
    for msg in sell_messages:
        print(msg)
    if sell_messages:
        print(f"You now have {player['coins']} GP!")
    else:
        print("You have no ore to sell.")
    print("------------------------------------------------------")
    requireInteraction()
    return endDay()

def handleMiningAt(x: int, y: int):
    """
    Handles mining if player steps on a mineral node and backpack space available.
    Update backpack accordingly. Return message string or None.
    """
    ore = getOreAt(x, y)
    if not ore:
        return None

    if not canMine(ore):
        return f"Your pickaxe is too weak to mine {ore}!"
    
    availableSpace = player['capacity'] - getBackpackLoad()
    if availableSpace <= 0:
        return "You can't carry any more, so you can't go that way."
    
    if not removeOreAt(x, y):
        return f"Unable to mine ore at {x}, {y}"
    
    minYield, maxYield = ORE_PIECES_RANGE[ore]
    # Yield is uniform random between min and max
    count = random.randint(minYield, maxYield)

    # limit by bp space to prevent overflow 
    if count > availableSpace:
        count = availableSpace
    player['backpack'][ore] += count

    return f"You mined {count} piece(s) of {ore}."

def replenishOre():
    """
    20% chance to replenish all ore nodes at start of day.
    """
    # Fixed Bug #2 - loading from save_file does not create original_map
    chance = random.random()
    if chance < 0.2:
        for y in range(max_map_height):
            for x in range(max_map_width):
                orig_tile = original_map[y][x]
                if orig_tile in ORES.keys():
                    mine_map[y][x] = orig_tile
        print("The ore veins seem to have replenished overnight!")
        requireInteraction()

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
    
    return False
    
def upgradePickaxe():
    """
    Upgrades the pickaxe of the user if they have a pickaxe that they
    can upgrade to and have enough money

    :return bool: True/False indicatating whether successful or not.
    """
    global player
    
    currPickaxe = player['pickaxe_level']
    nextPickaxe = currPickaxe + 1
    if nextPickaxe in PICKAXE_LEVELS:
        price = PICKAXE_LEVELS_PRICE[nextPickaxe]
        if player['coins'] >= price:
            player['coins'] -= price
            player['pickaxe_level'] += 1
            return True
    
    return False

    
def printMineStatus():
    """
    Displays the Status bar
    Turns left: %s Load: %s / %s Steps: %s
    """
    print(f"Turns left: {turns_left} Load: {getBackpackLoad()} / {player['capacity']} Steps: {player['steps_taken']}")
    
def printInMineView():
    """
    Displays Day, Viewport and Status bar
    """
    print("---------------------------------------------------")
    print(f"DAY {player['day']}")
    print("---------------------------------------------------")
    printViewportMap(player['viewport'], player['position'][0], player['position'][1])
    printMineStatus()
    print("(WASD) to move")
    print("(M)ap, (I)nformation, (P)ortal, (Q)uit to main menu")
    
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

def endDay():
    """Increment day, reset player position to town, turns etc, do win check."""
    player['day'] += 1
    player['position'] = (0, 0)
    # Redundant but keeping it for now
    player['portal_position'] = player['portal_position']
    revealNearbyFog(0, 0)
    replenishOre()
    if player['coins'] >= 500:
        handleWin()
        return True
    return False

def movePlayer(dx: int, dy: int):
    """
    Move player relative to their current pos if possible.
    Returns tuple(success, message)
    Updates player position and state if moved.

    :param dx: int x to move relative to current position
    :param dy: int y to move relative to current position
    """
    global turns_left, load

    if turns_left <= 0:
        return (False, "You are exhausted.")

    x, y = player['position']
    newx, newy = x + dx, y + dy

    if not checkBounds(newx, newy):
        return (False, "You can't move that way.")

    # check tile
    tile = mine_map[newy][newx]

    # check if player can go to ore
    isOre = tile in ORES.keys()

    if isOre:
        if getBackpackLoad() >= player['capacity']:
            return (False, "You can't carry any more, so you can't go that way.")

    # Move player
    player['position'] = (newx, newy)
    player['steps_taken'] += 1
    turns_left -= 1

    revealNearbyFog(newx, newy)

    message = None
    if tile == 'T':
        # Return to town triggered explicitly not here, handled in mine_loop()
        # but disallow move if mining full (already handled above), allow transit back
        pass
    elif isOre:
        message = handleMiningAt(newx, newy)
        # this is stupid, will change.
        if message and "mined" in message:
            mined_pieces = int(message.split()[2])
            available_space = player['capacity'] - getBackpackLoad()
            if mined_pieces == available_space and available_space < mined_pieces:
                message += f"\n...but you can only carry {available_space} more piece(s)!"

    return (True, message)

def handleMove(key: str):
    """
    Handle player's move inputs
    
    :param key: String ['w', 'a', 's', 'd'] only.
    """
    if key in ['w','a','s','d']:
        dx = dy = 0
        if key == 'w':
            dy = -1
        elif key == 'a':
            dx = -1
        elif key == 's':
            dy = 1
        elif key == 'd':
            dx = 1
        success, msg = movePlayer(dx, dy)
        if not success:
            print(msg)
            requireInteraction()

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


        # what if the player has upgraded to max, so we wont show it
        # if he doesnt have any pickaxe upgrade path.
        pickaxeTxt = None
        currPickaxe = player['pickaxe_level']
        nextPickaxe = currPickaxe + 1
        if nextPickaxe in PICKAXE_LEVELS:
            nextPickaxePrice = PICKAXE_LEVELS_PRICE[nextPickaxe]
            pickaxeTxt = f"(P)ickaxe upgrade to Level {nextPickaxe} to mine {PICKAXE_LEVELS.get(nextPickaxe)[-1]} ore for {nextPickaxePrice} GP"


        print("----------------------- Shop Menu -------------------------")
        if pickaxeTxt:
            print(pickaxeTxt)
        print(f"(B)ackpack upgrade to carry {nextCapacity} items for {price} GP")
        print(f"(M)agic torch to increase the viewport size to 5x5.")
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
                requireInteraction()
            else:
                displayError("Insufficient Funds", "You don't have enough GP for backpack upgrade.")
                continue
        elif choice == 'p':
            if upgradePickaxe():
                print(f"Congratulations! Your pickaxe is now Level {nextPickaxe}!")
                requireInteraction()
            else:
                displayError("Insufficient Funds", "You dont have enough GP for pickaxe upgrade.")
        elif choice == 'm':
            if playerBalance >= 50:
                player['coins'] -= 50
                player['viewport'] = 5
                print(f"Congratulations! Your viewport is now 5x5!")
                requireInteraction()
            else:
                displayError("Insufficient Funds", "You don't have enough GP for viewport upgrade.")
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
    return townMenuLoop()

def loadExistingGame():
    clearScreen()
    if loadGame():
        return townMenuLoop()

# Ending Handlers

def handleWin():
    """
    Handler function for when the player wins.
    """
    saveScore(player['name'], player['day'], player['steps_taken'], player['coins'])
    print(f"Woo-hoo! Well done, {player['name']}, you have {player['coins']} GP!")
    print(f"You now have enough to retire and play video games every day.")
    print(f"And it only took you {player['day']} days and {player['steps_taken']} steps! You win!")
    return True

# Game Loops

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
        print("(T)op Scores")
        print("------------------")

        choice = input("Your choice? ").strip().lower()
        if choice == 'n':
            newGame()
        elif choice == 'l':
            loadExistingGame()
        elif choice == 'q':
            print("Thank you for playing Sundrop Caves!")
            break
        elif choice == 't':
            clearScreen()
            printTopScores()
            requireInteraction()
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
            if mineGameLoop():
                requireInteraction()
                return
        elif choice == 'v':
            saveGame()
        elif choice == 'q':
            break
        else:
            continue

def mineGameLoop():
    """
    Main mine exploration Game Loop
    """

    global turns_left, current_position, turns_left
    player['position'] = player['portal_position']

    revealNearbyFog(player['position'][0], player['position'][1])

    while True:
        if turns_left <= 0:
            turns_left = 0
            print("You are exhausted.")
            if usePortal():
                return True
            break

        clearScreen()
        # Displays Viewport, Status bar and Menus. 
        printInMineView()
        
        action = input("Action? ").strip().lower()
        if action == 'q':
            # Should save on quit?
            # Currently not.
            break
        elif action == 'm':
            clearScreen()
            printMapInMines()
            requireInteraction()
        elif action == 'i':
            clearScreen()
            printPlayerInfo()
            printMineStatus()
            requireInteraction()
        elif action == 'p':
            if usePortal():
                return True
            break
        elif action in ['w','a','s','d']:
            handleMove(action)

mainGameLoop()