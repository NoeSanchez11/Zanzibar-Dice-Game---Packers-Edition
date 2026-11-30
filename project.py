# By submitting this assignment, I agree to the following:
# "Aggies do not lie, cheat, or steal, or tolerate those who do."
# "I have not given or received any unauthorized aid on this assignment."
# Names:
# Troy Cholak
# Isaac Smith
# Noe Sanchez
# Adrian Estrada
# Section: ENGR 102-538
# Assignment: Semester Project
# Date: 30 November, 2026
import os
import random
import time
import tkinter as tk
import turtle
from tkinter import messagebox
import winsound
# We made a seperate file for the kicking tiebreaker, but since only one file could be submitted, we added this to our main code
try: # In case the logo isn't downloaded either properly or at all
    from PIL import Image
except ImportError:
    Image = None
# Game settings
player = 1
round_number = 1
goal_width = 110
ball_speed = 38
ball_direction = 1
ball_moving = True # Means it is sliding back and forth
kicking = False
kick_speed = 16
game_over = False
# For any number of players
everyone = [] # Every player in the tiebreaker
alive = [] # Players who are still in
eliminated = [] # Players who are out in order
made = [] # Who made it
missed = {} # Who missed during the round and how far off they missed
scores = {} # Successful kicks per player
turn_index = 0
names = {}
result = [] # Best to worst
# ALl for later reference in the functions
waiting_to_leave = False
done_callback = None
window = None
screen = None
field = None
goal = None
football = None
scoreboard = None
message = None
logo = None
placements = None

def songs(filename):
    """Plays the theme song on loop in the menu"""
    folder = os.path.dirname(os.path.abspath(__file__))  # Gets the folder then the py then the location of the script it is running
    path = os.path.join(folder, filename)  # Goes to the folder and adds the file for a full path
    if os.path.exists(path):  # Ensures the path is there
        winsound.PlaySound(path, winsound.SND_FILENAME | winsound.SND_ASYNC | winsound.SND_LOOP)  # Plays the sound without freezing the frame and tells it what to play and how to play it, including the loop

def namez(p):
    """Returns the display name for a player number."""
    return names.get(p, f"Player {p}")

def logofile():
    """Looks for the logo next to this file and then in the current folder."""
    filename = "Green_Bay_Packers_logo.svg.webp"
    folder = os.path.dirname(os.path.abspath(__file__)) # The script's folder
    for place in [os.path.join(folder, filename), filename]: # Returns the first one found, and if not, None
        if os.path.exists(place):
            return place
    return None

def logoplacement():
    """Puts the Packers logo in the middle of the field or makes a backup G is drawn if the image can not load"""
    global logo
    logo = turtle.RawTurtle(screen)
    logo.penup() # Stop the trail
    source = logofile() # Looks for the image
    if Image != None and source != None:
        try:
            img = Image.open(source).convert("RGBA")
            img = img.resize((80, 55), Image.Resampling.LANCZOS) # Shrinks the logo
            gif = os.path.join(os.path.dirname(source), "Green_Bay_Packers_logo.gif")
            img.save(gif) # Saves a gif copy of the logo since turtle can only take gifs
            screen.register_shape(gif)
            logo.shape(gif)
            logo.goto(0, 0) # Centers it
            return
        except Exception as error:
            print("Could not load the logo image:", error)
    else: # Makes a backup logo
        print("Logo not found. Drawing a backup logo.")
    logo.hideturtle()
    logo.goto(0, -35)
    logo.color("#FFB612", "#203731") # For the colors found for the tiebreaker, we picked them with https://www.canva.com/colors/color-wheel/
    logo.pensize(6)
    logo.pendown()
    logo.begin_fill()
    logo.circle(35)
    logo.end_fill()
    logo.penup()
    logo.goto(0, -22)
    logo.write("G", align="center", font=("Arial", 32, "bold"))

def drawfield():
    """Draws the field, the yard lines, and the numbers."""
    field.clear()
    field.penup()
    field.goto(-400, -300) # Goes to the bottom left corner and fills the field with green color
    field.color("#286B3D")
    field.begin_fill()
    for side in range(2): # Sets up the yard lines
        field.forward(800)
        field.left(90)
        field.forward(550)
        field.left(90)
    field.end_fill()
    field.color("#F4E8C1")
    field.pensize(2)
    for y in range(-250, 251, 50): # Draws the yard lines across
        field.penup()
        field.goto(-400, y)
        field.pendown()
        field.goto(400, y)
    field.pensize(5) # Makes a thick border
    field.penup()
    field.goto(-400, -250)
    field.pendown()
    field.goto(400, -250)
    field.goto(400, 250)
    field.goto(-400, 250)
    field.goto(-400, -250)
    field.penup()
    field.color("#F4E8C1")
    field.pensize(1) # Sets up the text for the yard lines
    for y in [-200, -100, 0, 100, 200]:
        field.goto(-385, y - 8)
        field.write("20", font=("Courier", 12, "bold"))
        field.goto(350, y - 8)
        field.write("20", font=("Courier", 12, "bold"))

def drawgoalposts():
    """Draws the goalposts at the current width"""
    goal.clear() # Erases the old goal posts
    goal.color("yellow")
    goal.pensize(8)
    goal.penup()
    goal.goto(-goal_width, 200)
    goal.pendown()
    goal.goto(-goal_width, 290)
    goal.penup()
    goal.goto(goal_width, 200)
    goal.pendown()
    goal.goto(goal_width, 290)
    goal.penup()
    goal.goto(-goal_width, 200)
    goal.pendown()
    goal.goto(goal_width, 200)
    goal.penup()
    goal.goto(0, 200)
    goal.pendown()
    goal.goto(0, 160)

def drawscoreboard(show_turn=True):
    """Shows the title, every player's score, the round, and what turn it is"""
    scoreboard.clear()
    scoreboard.penup()
    scoreboard.goto(0, 310)
    scoreboard.color("white")
    scoreboard.write("Tiebreaker!", align="center", font=("Courier", 24, "bold"))
    spot = 0
    for p in everyone:
        if spot % 2 == 0: # Draws even spots
            x = -350
        else: # Draws odd spots
            x = 160
        y = 275 - 25 * (spot // 2) # Puts each pair on one row and moves rows 25 pixels lower
        scoreboard.goto(x, y)
        if p in eliminated: # For when a user misses
            scoreboard.write(f"{namez(p).upper()}: OUT", font=("Courier", 14, "bold"))
        else:
            scoreboard.write(f"{namez(p).upper()}: {scores[p]}", font=("Courier", 14, "bold"))
        spot += 1
    scoreboard.goto(0, 245)
    scoreboard.write(f"ROUND: {round_number}", align="center", font=("Courier", 14, "bold"))
    if show_turn: # Writes which turn it is at the bottom and it is turned off when the game is over
        scoreboard.goto(0, -325)
        scoreboard.write(f"{namez(player).upper()}'S TURN - PRESS SPACE TO KICK", align="center", font=("Courier", 13, "bold"))


def showmessage(text, color="#F5D547"):
    """Writes a message in the middle of the field"""
    message.clear()
    message.goto(0, 50)
    message.color(color)
    message.write(text, align="center", font=("Courier", 25, "bold")) # Writes it centered


def ballreset():
    """Puts the ball back at the start and make it move again"""
    global ball_moving, kicking, ball_direction # Allows the function to change these
    football.goto(0, -230)
    ball_moving = True
    kicking = False
    ball_direction = random.choice([-1, 1]) # Either picks left or right for start direction


def moveball():
    """Slides the ball back and forth"""
    global ball_direction
    if not ball_moving or game_over:
        return
    x = football.xcor() # Gets the position of the ball
    x += ball_speed * ball_direction
    if x >= 300: # Bounces it at the edges
        ball_direction = -1
    if x <= -300:
        ball_direction = 1
    football.setx(x) # Allows the ball to move


def kickball():
    """Kicks the ball or finishes when everyone's done kicking"""
    global kicking, ball_moving
    if game_over:
        leave()
        return
    if kicking:
        return
    kicking = True # Allows the kick to start
    ball_moving = False # Stops the sliding
    message.clear()

def clickkick(x, y):
    """Lets the mouse click to kick the ball too"""
    kickball()

def itsgood():
    """Sees if the kick is good and moves on to the next player"""
    global kicking, turn_index, player
    x = football.xcor() # Finds the position of the ball
    kicking = False # Ends the kick
    if abs(x) < goal_width - 8: # Means it is within the goal posts
        made.append(player)
        scores[player] += 1
        showmessage(f"{namez(player).upper()}: IT'S GOOD!", "#7CFF75")
    else: # Saves how far off the kick was too
        missed[player] = abs(x)
        showmessage(f"{namez(player).upper()}: MISSED!", "#FF5555")
    turn_index += 1 # To go onto the next kicker
    if turn_index >= len(alive): # Everyone kicked
        decision()
    else: # Goes to the next kicker
        player = alive[turn_index]
        ballreset()
    if not game_over: # Refreshes scoreboard
        drawscoreboard()

def decision():
    """Decides who is out and what happens next after everyone has kicked"""
    global turn_index, player, round_number, goal_width, ball_speed, made, missed
    if len(made) == 0: # In the case no one makes it then it resets
        showmessage("NOBODY MADE IT!\nSTARTING OVER!", "#FF5555")
        round_number = 1
        goal_width = 110
        ball_speed = 38
        for p in alive:
            scores[p] = 0
    elif len(missed) == 0: # It will narrow the goal but never below 20 and will instead speed up the ball
        showmessage("ROUND COMPLETE!", "#F5D547")
        round_number += 1
        goal_width = max(20, goal_width - 10)
        ball_speed += 1
    else:
        text = ""
        for p in sorted(missed, key=missed.get, reverse=True): # Goes through who missed with the worst first and takes into account how far off
            eliminated.append(p) # Adds them onto the eliminated dictionary and removes them from the remaining player one
            alive.remove(p)
            text += f"{namez(p).upper()} OUTTA HERE!\n"
        showmessage(text, "#FF5555")
        if len(alive) == 1: # Ends the game if there is a winner
            endgame()
            return
        round_number += 1
        goal_width = max(20, goal_width - 10)
        ball_speed += 1
    drawgoalposts() # Resets everything
    made = []
    missed = {}
    turn_index = 0
    player = alive[0]
    ballreset()

def allowleave():
    """Lets the player continue and waits a bit so noone skips by accident"""
    global waiting_to_leave
    waiting_to_leave = True

def endgame():
    """Shows the winner and the final placements."""
    global game_over, ball_moving, result
    game_over = True # Stops and hides everything
    ball_moving = False
    football.hideturtle()
    winner = alive[0]
    result = [winner]
    for i in range(len(eliminated) - 1, -1, -1): # Counts backwards from the eliminated list for placement
        result.append(eliminated[i])
    showmessage(f"{namez(winner).upper()} WINS!", "#7CFF75")
    drawscoreboard(False)
    scoreboard.goto(0, 0)
    scoreboard.color("#F5D547")
    scoreboard.write("GAME OVER", align="center", font=("Courier", 32, "bold"))
    text = "FINAL PLACEMENT\n"
    place = 1
    for p in result: # Printing placements
        text += f"{place}. {namez(p).upper()}\n"
        place += 1
    text += "PRESS SPACE TO CONTINUE"
    placements.clear()
    placements.goto(0, -240)
    placements.color("white")
    placements.write(text, align="center", font=("Courier", 13, "bold"))
    screen.ontimer(allowleave, 1500) # So then the user does not skip the results

def leave():
    """Closes the tiebreaker window and hands the placements back to the dice game"""
    global waiting_to_leave
    if not waiting_to_leave:
        return
    waiting_to_leave = False # Prevents from leaving triggering twice
    window.destroy()
    done_callback(result) # Calls to the main file with the placements

def blockingclose():
    """Ignores the close button so the tiebreaker can not be abandoned"""
    pass

def gameloop():
    """Moves the ball and redraws it about 50 times a second"""
    if game_over:
        return
    if kicking:
        football.sety(football.ycor() + kick_speed) # Moves the ball up and checks the kick when it reaches the goal height
        if football.ycor() >= 200:
            itsgood()
    else: # Slides the ball
        moveball()
    screen.update() # Redraws the screen
    screen.ontimer(gameloop, 20) # Runs the game loop again after a brief pause

def runningtie(parent, players, player_names, done):
    """Opens the tiebreaker. The done(order) function is called with the players from best to worst"""
    global screen, window, field, goal, football, scoreboard, message, placements
    global player, round_number, goal_width, ball_speed, ball_direction, ball_moving
    global kicking, game_over, everyone, alive, eliminated, made, missed, scores
    global turn_index, names, result, waiting_to_leave, done_callback
    songs("STADIUMPULSE.wav")
    player_list = list(players)
    everyone = list(player_list)
    alive = list(player_list)
    eliminated = [] # From here is just resetting varables and setting up the tiebreaker
    made = []
    missed = {}
    scores = {}
    for p in player_list:
        scores[p] = 0
    turn_index = 0
    names = player_names
    result = []
    waiting_to_leave = False
    done_callback = done
    player = alive[0]
    round_number = 1
    goal_width = 110
    ball_speed = 38
    ball_direction = 1
    ball_moving = True
    kicking = False
    game_over = False
    window = tk.Toplevel(parent)
    window.title("Tiebreaker! Kick the Field Goal!")
    left = (window.winfo_screenwidth() - 900) // 2 # Finds the center of the window
    top = max(0, (window.winfo_screenheight() - 740) // 2) # Stops it from going off the top of the short screens
    window.geometry(f"900x700+{left}+{top}")
    window.resizable(False, False) # Locks the frame size
    window.protocol("WM_DELETE_WINDOW", blockingclose) # Replaces the exit button with the exit blocker function
    window.attributes("-topmost", True) # Keeps the program above the fullscreen window
    canvas = tk.Canvas(window, width=900, height=700, highlightthickness=0)
    canvas.pack()
    screen = turtle.TurtleScreen(canvas)
    screen.bgcolor("green")
    screen.tracer(0)
    field = turtle.RawTurtle(screen)
    field.hideturtle()
    field.speed(0)
    goal = turtle.RawTurtle(screen)
    goal.hideturtle()
    goal.speed(0)
    football = turtle.RawTurtle(screen)
    football.shape("circle")
    football.color("brown")
    football.penup()
    football.speed(0)
    football.goto(0, -230)
    scoreboard = turtle.RawTurtle(screen)
    scoreboard.hideturtle()
    scoreboard.penup()
    scoreboard.speed(0)
    message = turtle.RawTurtle(screen)
    message.hideturtle()
    message.penup()
    message.speed(0)
    placements = turtle.RawTurtle(screen)
    placements.hideturtle()
    placements.penup()
    placements.speed(0)
    drawfield()
    drawgoalposts()
    logoplacement()
    drawscoreboard()
    showmessage("GET READY!", "#F5D547")
    window.lift() # Brings the screen to the front of everything
    window.focus_force() # Focuses the keyboard to that window
    screen.listen()
    screen.onkey(kickball, "space") # Makes spacebar the clicker
    screen.onclick(clickkick) # Makes a click the same
    screen.ontimer(gameloop, 20) # Starts the animation


# Now onto our main code
# For these colors, we went to imagecolorpicker.com and imported Green Bay Packers Logo
GREEN = "#203731"
DARKGREEN = "#223c2f"
GOLD = "#ffb612"
WHITE = "#FFFFFF"
FONT = "EB Garamond"
dice = [1, 2, 3, 4, 5, 6]
dicerolls = 3
rolls = {}
chips = {}
names = {}
startchips = 20
winners = "zanzibar_history.txt" # Where all previous winners are stored
points = {1: 100, 2: 2, 3: 3, 4: 4, 5: 5, 6: 60} # For when you need to sum up the score when it is not Zanzibar, three-of-a-kind, or 1,2,3
# All the ways someone can answer the yes or no questions
yesvariants=["yes", "yeah", "yea", "ye", "yessir", "yuh", "yep", "ya", "yay", "sure", "ok", "okay", "bet", "am", "absolutely", "affirmative", "satisfied", "very", "really", "guess", "do", "si","ja", "please"]
novariants=["no", "nah", "na", "naw", "nay", "nope", "nuh", "not", "unsatisfied", "unsatisfactory", "again", "don't","nein"]
questions = [
    "Do you want to roll the die? (Yes/No)",
    "It's a yes or no question buddy (Yes/No)",
    "You get one more chance or we're skipping you",
] # Every single prompt that appears when a user does not use any of the yes or no variants
# Sets the text for the rulebook tab
RULES = """Every player starts with 20 chips. Each round, everyone rolls three dice.
After your first roll you may roll again if you are not satisfied, up to three rolls.
The next player can use at most as many rolls as you used. Skipping does not change the limit.

Ranking, best to worst: 4-5-6 (Zanzibar), then 111 down to 666,
then everything else by points (1 = 100, 6 = 60, the rest face value),
then 1-2-3, then skipped players.

The worst roll loses the round and collects chips from everyone else:
4 chips from a 4-5-6, 3 from a three of a kind, 2 from a 1-2-3,
and 1 from any other roll. The game ends when someone runs out of chips.

HOW TO USE: click Play, enter the number of players, then click Yes or No
(or type your answer, like "yeaaah" or "nope", and press Enter)."""

app = tk.Tk() # Creates the program window that everything else lives in
app.title("Zanzibar - Packers Edition")
app.configure(bg=GREEN)
app.attributes("-fullscreen", True) # Sets it to fullscreen

root = tk.Frame(app, width=760, height=720, bg=GREEN) # Builds a box within the 760x720 box
root.pack_propagate(False) # Stops the frame from shrinking/growing and collapsing, losing its fized size
root.place(relx=0.5, rely=0.5, anchor="center") # Puts the frame in the center of the window, 50% across and 50% down and is centered on that point

def quitting():
    """Asks for confirmation then goes back to the main menu"""
    if messagebox.askyesno("Quit", "Are you sure you want to quit to the main menu?"): # Opens yes or no pop-up and returns to the menu if yes
        mainmenu()
# Below creates the button attached to the app frame, not the 760x720 frame so it stays in the corner, and runs the quitting function when clicked
quitbutton = tk.Button(app, text="Quit", command=quitting, width=8, font=(FONT, 14, "bold"), bg = GOLD, fg = GREEN, activebackground=WHITE, activeforeground=GREEN, relief="flat", cursor = "hand2", pady = 6)
# The rest is customization, including a flat style button
def showquitting():
    """Pins the Quit button to the bottom right corner of the program"""
    quitbutton.place(relx = 1.0, rely = 1.0, anchor = "se", x = -20, y =- 20) # Bottom right corner, or se=southeast, the x and y = -20 is so there's space from the frame and the button
    quitbutton.lift() # Makes sure the green frame doesn't overlap the button

def hidequitting():
    """Hides the Quit button to the bottom right corner of the program"""
    quitbutton.place_forget() # Hides the button with place_forget

def exitfullscreen(event):
    """Leaves fullscreen when you click Escape"""
    width = 760 # Shrinks back to this frame
    height = 720
    app.attributes("-fullscreen", False)
    x = (app.winfo_screenwidth() - width) // 2 # Finds the center of the screen
    y = (app.winfo_screenheight() - height) // 2
    app.geometry(f"{width}x{height}+{x}+{y}") # Ensures it is center so then it doesn't jump to a random corner

app.bind("<Escape>", exitfullscreen) # Press Escape to escape fullscreen
state = {} # Stores things from current players to chips and round results
ui = {} # Stores widgets so then they can change as the game progresses

def squash(word):
    """Removes punctuation and repeated letters from a user's input"""
    result = ""
    for letter in word:
        if letter.isalpha():
            if result == "" or letter != result[-1]: # Adds the letter if it is not repeated into a list
                result += letter
    return result

def readanswer(text):
    """Reads the squashed word and returns a 'yes' or a 'no' based on what is typed. If it is unclear, it will return None."""
    foundyes = False
    foundno = False
    for word in text.strip().lower().split(): # Gets every single word into a list in lowercase
        word = squash(word)
        for variant in yesvariants:
            if word == squash(variant):
                foundyes = True
        for variant in novariants:
            if word == squash(variant):
                foundno = True
    if foundyes and foundno: # In case they type in 'okay fine my answer is no' or something along those lines
        return "no"
    if foundyes and not foundno:
        return "yes"
    if foundno and not foundyes:
        return "no"
    return None

def score(playernum):
    """Makes a player's roll into a number so we can begin a ranking system"""
    r = sorted(rolls[playernum])
    if r == [0, 0, 0]: # Skipped and dead last
        return 0
    if r == [4, 5, 6]: # Zanzibar, the highest
        return 1000
    if r == [1, 2, 3]: # Lowest ranked one that is not sum
        return 1
    if r[0] == r[1] and r[1] == r[2]: # Ranks the three-of-a-kinds
        return 400 - r[0]
    total = 0
    for die in r:
        total += points[die]
    return total

def rank():
    """Returns the players from best roll to worst."""
    return sorted(rolls, key=score, reverse=True) # Reverses it from best to worst

def chipvalue(playernum):
    """How many chips this player's roll pays the loser."""
    r = sorted(rolls[playernum])
    if r == [0, 0, 0]:
        return 0
    if r == [4, 5, 6]:
        return 4
    if r[0] == r[1] and r[1] == r[2]:
        return 3
    if r == [1, 2, 3]:
        return 2
    return 1 # What sums gives

def givechips(order):
    """Moves the chips from every other player to the round's loser and returns some messages."""
    messages = []
    loser = order[-1]
    messages.append(f"{names[loser]} lost the round!")
    for playernum in order:
        if playernum != loser:
            owed = min(chipvalue(playernum), chips[playernum])
            chips[playernum] -= owed
            chips[loser] += owed
            messages.append(f"{names[playernum]} pays {owed} to {names[loser]}")
    return messages

def runoutwin():
    """Returns True for any player that has run out of chips."""
    for playernum in chips:
        if chips[playernum] == 0:
            return True
    return False

def chipsof(playernum):
    """Returns each player's chip count for sorting."""
    return chips[playernum]

def saveresult(winner):
    """Add the winner of this game to the history file."""
    stamp = time.strftime("%Y-%m-%d %H:%M") # Formats the date and time for when a player wins
    file = open(winners, "a") # "a" will append things to the file and keeps the old data so it doesn't get wiped
    file.write(f"{stamp} - {names[winner]} won with {chips[winner]} chips\n")
    file.close()

def history():
    """Read the winners file and return its lines."""
    if not os.path.exists(winners):
        return [] # Returns an empty list if there is no file
    file = open(winners, "r")
    lines = file.read().strip().split("\n") # Reads the file, removes trailing whitespace, and breaks the string into a list per each newline
    file.close()
    if lines == [""]:
        return [] # Will return an empty list for an empty file
    return lines # Returns the list

def screenclean():
    """Remove everything from the window so a new screen can be built."""
    hidequitting()
    for widget in root.winfo_children(): # The winfo_children will return a list of the widgets
        widget.destroy() # Clears off all of the widgets
    ui.clear() # Will clear the ui dictionary so that new widgets can come up and not older widgets

def labelling(parent, text, size=14, color=WHITE, bold=False):
    """Create a green-background label."""
    weight = "bold" if bold else "normal" # Sets font boldness parameters
    return tk.Label(parent, text=text, font=(FONT, size, weight), fg=color, bg=GREEN, wraplength=700) # Sets all customizations and warps text that extends past 700 pixels so it can fit in the frame

def makebutton(parent, text, command, width=22):
    """Create a gold button."""
    return tk.Button(parent, text=text, command=command, width=width, font=(FONT, 14, "bold"),
                     bg=GOLD, fg=GREEN, activebackground=WHITE, activeforeground=GREEN,
                     relief="flat", cursor="hand2", pady=6) # Makes a clickable button, parent acts as the frame, text=text will act as a placeholder for eventual text desired, command for what the button does when it is clicked, so on and so forth

def createcanvas(parent):
    """Create a canvas with a turtle on it for drawing dice."""
    canvas = tk.Canvas(parent, width=560, height=200, bg=DARKGREEN, highlightthickness=2,
                       highlightbackground=GOLD) # highlights for a nice border to the window
    screen = turtle.TurtleScreen(canvas)
    screen.bgcolor(DARKGREEN)
    screen.tracer(0) # This is so the dice are not being drawn but instead appear
    pen = turtle.RawTurtle(screen)
    pen.hideturtle()
    pen.speed(0)
    pen.penup()
    ui["screen"] = screen # Saves the screen as the string screen for later reference
    ui["pen"] = pen # Does the same for pen
    return canvas

def drawdie(x, y, value):
    """Draws one gold die with green dots"""
    pen = ui["pen"]
    size = 80 # Sets the dice size to 80 units wide and tall
    pen.goto(x, y)
    pen.color(WHITE, GOLD) # The white is the outline and the gold is the filling inside
    pen.pendown()
    pen.begin_fill()
    for side in range(4): # Makes the perimeter
        pen.forward(size)
        pen.left(90)
    pen.end_fill() # Fills with gold
    pen.penup()
    spots = {
        1: [(0.5, 0.5)],
        2: [(0.25, 0.75), (0.75, 0.25)],
        3: [(0.25, 0.75), (0.5, 0.5), (0.75, 0.25)],
        4: [(0.25, 0.25), (0.25, 0.75), (0.75, 0.25), (0.75, 0.75)],
        5: [(0.25, 0.25), (0.25, 0.75), (0.5, 0.5), (0.75, 0.25), (0.75, 0.75)],
        6: [(0.25, 0.2), (0.25, 0.5), (0.25, 0.8), (0.75, 0.2), (0.75, 0.5), (0.75, 0.8)],
    }
    for spot in spots.get(value, []): # Looks up the
        pen.goto(x + spot[0] * size, y + spot[1] * size) # Helps move the dice dots to the real position
        pen.dot(14, GREEN) # Makes the dot 14 units wide for each spot

def displaceroll(values, shake=0):
    """Clears the canvas and draws the dice with slight displacement for a nice looking rolling animation."""
    pen = ui["pen"]
    pen.clear()
    for i in range(len(values)):
        dx = random.randint(-shake, shake) # Chooses a random amount of displacement for the x position *
        dy = random.randint(-shake, shake) # Same thing for the y position *
        drawdie(-150 + i * 110 + dx, -40 + dy, values[i]) # First dice starts at -150 and each are 110 to the right with the nudge dx. Sits 40 units below center with the slight dy nudge. After all that, it sets the number on the dice
    ui["screen"].update()

def animateroll(final, frame, done): # Final is the roll, frame is the animation step, and done is a function to run after the animation is done
    """Shakes the dice a bit and then settles."""
    if "pen" not in ui: # Ensures the program doesn't crash in case the screen changes while the animation is going on
        return
    if frame < 14: # Does the shaking of the dice for 13 frames
        faces = []
        for i in range(len(final)):
            faces.append(random.choice(dice)) # Random faces while it rolls
        displaceroll(faces, 8) # 8 unit displacement for the shaking effect
        root.after(70, animateroll, final, frame + 1, done)  # Wait 70 milliseconds, make the next animation of the rolls, schedule the next frame until it finishes 13 frames
    else:
        displaceroll(final) # After 13 frames, that is the real roll
        done()

def menudice():
    """Keep the menu dice flipping to random faces"""
    if "menu" not in ui: # Allows the drawn things on the menu canvas wipe off once the ui is cleared
        return
    faces = []
    for i in range(dicerolls):
        faces.append(random.choice(dice))
    displaceroll(faces, 3) # It will have a more gentle shake
    root.after(700, menudice) # Will roll slower

def chipcount():
    """Shows every player's chip count at the top of the game screen."""
    text = ""
    for playernum in chips:
        text += f"P{playernum}: {chips[playernum]}    " # Spaces are so every player can be separated
    ui["chips"].config(text=text) # Updates the ui for chips without having to change the entire screen *

def inputs(on):
    """Turns the answer box and Yes/No buttons on or off."""
    mode = "normal" if on else "disabled"
    ui["entry"].config(state=mode) # Takes the entry box and sets the state to mode
    ui["yes"].config(state=mode) # State is depended on the mode of the set inputs function
    ui["no"].config(state=mode)
    if on:
        ui["entry"].focus_set() # Automatically allows you to start typing in the text box without clicking it

def gamescreen():
    """Build the screen where rolling happens."""
    screenclean()
    showquitting()
    labelling(root, "ZANZIBAR", 28, GOLD, True).pack(pady=(10, 0)) # The padding is so the interface is not crammed
    ui["round"] = labelling(root, "", 18, WHITE, True)
    ui["round"].pack()
    ui["chips"] = labelling(root, "", 14, GOLD, True)
    ui["chips"].pack(pady=4)
    createcanvas(root).pack(pady=8) # Stacks widgets from top to bottom with an 8 unit pad or gap
    ui["msg"] = labelling(root, "", 16, WHITE, True)
    ui["msg"].pack(pady=8)
    row = tk.Frame(root, bg=GREEN)
    row.pack(pady=6)
    ui["entry"] = tk.Entry(row, font=(FONT, 14), width=16)
    ui["entry"].grid(row=0, column=0, padx=6)
    ui["entry"].bind("<Return>", enterpressed)
    ui["yes"] = makebutton(row, "Yes", lambda: answer("yes"), 8) # Function runs answer("yes") when called
    ui["yes"].grid(row=0, column=1, padx=6)
    ui["no"] = makebutton(row, "No", lambda: answer("no"), 8)
    ui["no"].grid(row=0, column=2, padx=6)
    chipcount()

def startgame(users):
    """Gives everyone chips and starts the first round."""
    songs("4X4.wav")
    state["users"] = users
    state["round"] = 1
    chips.clear() # Ensure no chip counts from last game come back
    for playernum in range(1, users + 1): # Starts everyone with the 20 chips
        chips[playernum] = startchips
    state["order"] = []
    for playernum in range(1, users + 1): # Organizes from best to worst
        state["order"].append(playernum)
    startround()

def startround():
    """Resets the rolls and begin the first player's turn."""
    rolls.clear() # Makes sure no previous rolls are stored
    state["maxrolls"] = 3
    state["turn"] = -1
    gamescreen()
    nextplayer()

def nextplayer():
    """Move to the next player or ends the round if everyone has gone."""
    if "round" not in ui:
        return
    state["turn"] += 1
    if state["turn"] >= state["users"]:
        endround() # Ensures that the round ends when all of the players have gone
        return
    state["player"] = state["order"][state["turn"]] # The next player is looked up from the order list
    ui["round"].config(text=f"Round {state['round']} - {names[state['player']]}") # Updates the label at the top stating round number and player name
    displaceroll([0, 0, 0]) # Draws three blank dice before rolling
    state["mode"] = "roll"
    state["attempts"] = 0 # Resets the invalid answer counter since they get three chances
    state["busy"] = False # Makes the game ready for input and becomes true during the short pause between turns
    inputs(True) # Makes the Yes or No available and automatically places the cursor in the box
    ui["msg"].config(text=questions[0]) # Returns the first message label for rolling

def enterpressed(things): # It crashes without an object to hold tkinter information
    """Sends the typed answer when Enter is pressed."""
    answer(ui["entry"].get()) # Entry is the answer box and the get function receives the user input

def answer(text):
    """Handles a typed or clicked Yes or No answer for the current question"""
    if state["busy"]: # For the dice rolling or the pause between turns
        return
    ui["entry"].delete(0, "end") # Removes all old text after putting an invalid answer
    reply = readanswer(text) # Reads your answer as a yes, no, or None
    if state["mode"] == "roll": # Decides which question is gonna be asked
        rollanswer(reply)
    else:
        satisfiedanswer(reply)

def startmenumusic():
    """Starts the menu music unless it's already playing"""
    if state.get("music") != True:
        songs("NFLMenu.wav")
        state["music"] = True

def stopmenusong():
    """Stops the menu song"""
    winsound.PlaySound(None, winsound.SND_PURGE)
    state["music"] = False

def rollanswer(reply):
    """Deals with the answer to do you want to roll"""
    playernum = state["player"]
    if reply == None: # Answer was invalid
        state["attempts"] += 1
        if state["attempts"]<len(questions):
            ui["msg"].config(text=questions[state["attempts"]]) # Follow-up question
        else:
            rolls[playernum] = [0, 0, 0]
            ui["msg"].config(text="You got skipped XDXDXD!!!") # Skips them
            finishturn(state["maxrolls"])
    elif reply == "no": # Passes
        rolls[playernum] = [0, 0, 0]
        ui["msg"].config(text="You passed this round.")
        finishturn(state["maxrolls"])
    else: # Uses the first roll
        state["used"] = 1
        startroll()

def startroll():
    """Rolls the dice and plays the rolling animation"""
    state["busy"] = True # Runs the animation so user can't stop it while it is rolling
    inputs(False)
    ui["msg"].config(text="Rolling...")
    final = []
    for i in range(dicerolls):
        final.append(random.choice(dice))
    state["current"] = final # Saves the roll
    animateroll(final, 0, afterroll) # Final is the roll landed on, 0 is the starting frame, the function after will give instructions on what to do after the roll is complete

def afterroll():
    """Shows the roll and asks if they are satisfied with it"""
    r = state["current"] # Gets the roll
    text = f"You rolled a {r[0]}, {r[1]}, and {r[2]}!" # Shows the roll and the order in which it was rolled
    if state["used"] < state["maxrolls"]: # Checks if the player still has rolls left
        state["mode"] = "satisfied" # Switched to the satisfied question
        state["mumbles"] = 0 # Counts the amount of invalid answers
        ui["msg"].config(text=text + "\nAre you satisfied with your roll? (Yes/No)") # Shows the roll and then this question in the next line
        state["busy"] = False # Now the player can answer
        inputs(True)
    else: # Shows the roll and nothing else because they ran out
        ui["msg"].config(text=text)
        rolls[state["player"]] = r # Stores the rolls
        finishturn(state["used"]) # Ends the turn with the rolls they used

def satisfiedanswer(reply):
    """Deals with the answers to the satisfied question"""
    keep = False
    if reply == None: # Unclear answer
        state["mumbles"] += 1
        if state["mumbles"] == 1: # Second chance
            ui["msg"].config(text="I didn't quite catch that speak up instead of mumbling\n"
                                  "Are you satisfied with your roll? (Yes/No)")
            return
        ui["msg"].config(text="I can't hear you but I assume you're keeping your score, NEXT!") # Keeps their turn, we do not got all day
        keep = True
    elif reply == "yes": # Locks in the roll
        ui["msg"].config(text="Roll locked in!")
        keep = True
    if keep: # If they said yes or the answer was unclear
        rolls[state["player"]] = state["current"]
        finishturn(state["used"]) # Ends the players roll and passes the roll limit to the next person
    else: # Rolls the dice again and adds one to the limit of rolls
        state["used"] += 1
        startroll()

def finishturn(newmax):
    """Ends this player's turn and passes the roll limit to the next player"""
    state["maxrolls"] = newmax # Sets the new limit of rolls to the next player
    state["busy"] = True # Runs a pause before the next turn
    inputs(False) # Freezes the screen until the pause is over
    root.after(2000, nextplayer) # Waits 2 seconds before letting the next player take their turn

def tiegroups(order):
    """Returns the list of players who rolled exactly the same score"""
    groups = []
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and score(order[j + 1]) == score(order[i]): # Checks if the next player has the same score
            j += 1
        if j > i:
            groups.append(order[i:j + 1])
        i = j + 1
    return groups

def resolvingties(order, groups):
    """Plays the tiebreaker for each tied group, one group at a time"""
    if len(groups) == 0: # No ties left so the round ends with the order
        finishround(order)
        return
    state["tie_order"] = order
    state["tie_groups"] = groups
    screenclean()
    labelling(root, "TIEBREAKER IN PROGRESS...", 28, GOLD, True).pack(pady=(250, 0)) # Shows a message while the kicker file plays
    runningtie(root, groups[0], names, finishtie)

def finishtie(result):
    """Puts the tiebreaker placements into the round ranking"""
    order = state["tie_order"]
    groups = state["tie_groups"]
    start = order.index(groups[0][0]) # From the first player finds their position to find where the group begins
    order[start:start + len(groups[0])] = result # Replaces the slice with new placements
    if len(groups) == 1:  # Brings back music
        songs("4X4.wav")
    resolvingties(order, groups[1:]) # Goes again with the same group but the one just played and when all are done it shows the results

def finishround(order):
    """Ranks everyone, distributes the chips, and shows the round results"""
    state["order"] = order # To ensure the top scorer goes first next round and last place last
    notes = givechips(order) # Distributes the chips and returns the message
    screenclean()
    showquitting()
    best = order[0]
    labelling(root, f"Round {state['round']} Results", 28, GOLD, True).pack(pady=(14, 4))
    if score(best) == 0:
        labelling(root, "Everybody skipped!", 18, WHITE, True).pack()
    else:
        labelling(root, f"{names[best]} takes the round!", 18, WHITE, True).pack()
    createcanvas(root).pack(pady=8)
    displaceroll(rolls[best])
    columns = tk.Frame(root, bg=GREEN) # Columns are to hold the texts side by side with a box
    columns.pack(pady=8)
    ranking = ""
    place = 1
    for playernum in order:
        ranking += f"{place}. {names[playernum]}: {rolls[playernum]}\n"
        place += 1
    tk.Label(columns, text=ranking, font=(FONT, 13), fg=WHITE, bg=GREEN, justify="left").grid(row=0, column=0, padx=20) # Ranking lined up on the first line
    tk.Label(columns, text="\n".join(notes), font=(FONT, 13), fg=GOLD, bg=GREEN, justify="left").grid(row=0, column=1, padx=20) # Puts the chip message on the right column
    totals = ""
    for playernum in chips:
        totals += f"{names[playernum]}: {chips[playernum]}   "
    labelling(root, totals, 15, GOLD, True).pack(pady=6)
    if runoutwin(): # Someone ran out of chips
        makebutton(root, "See Final Results", gameover).pack(pady=8)
    else:
        makebutton(root, "Next Round", nextround).pack(pady=8)

def endround():
    """Ranks everyone and settles any ties before showing results"""
    order = rank()
    resolvingties(order, tiegroups(order))

def nextround():
    """Starts the next round"""
    state["round"] += 1 # Adds one more to the round number
    startround()

def gameover():
    """Shows the winner and final chip counts and save the result"""
    screenclean()
    standings = sorted(chips, key=chipsof, reverse=True) # Sorts players from most chips to least
    winner = standings[0] # Most chips
    saveresult(winner)
    labelling(root, "GAME OVER", 40, GOLD, True).pack(pady=(40, 10))
    labelling(root, f"{names[winner]} wins with {chips[winner]} chips!", 22, WHITE, True).pack(pady=10)
    lines = ""
    for playernum in standings:
        lines += f"{names[playernum]}: {chips[playernum]} chips\n"
        if chips[playernum] == 0:
            lines = lines.rstrip("\n") + "  (ran out of chips!)\n"
    labelling(root, lines, 16, GOLD).pack(pady=10) # Shows the standings
    makebutton(root, "Back to Menu", mainmenu).pack(pady=20)

def mainmenu():
    """Builds the main menu"""
    screenclean()
    startmenumusic()
    ui["menu"] = True
    labelling(root, "ZANZIBAR", 52, GOLD, True).pack(pady=(30, 0))
    labelling(root, "Dice Game - By Seal Team 6", 16, WHITE).pack(pady=(0, 14))
    createcanvas(root).pack(pady=6)
    menudice()
    makebutton(root, "Play", setup).pack(pady=7)
    makebutton(root, "Rules and Instructions", rules).pack(pady=7)
    makebutton(root, "Past Winners", historian).pack(pady=7)
    makebutton(root, "Quit", app.destroy).pack(pady=7)

def rules():
    """Shows the rules and instructions."""
    screenclean()
    labelling(root, "RULES", 32, GOLD, True).pack(pady=(30, 10))
    tk.Label(root, text=RULES, font=(FONT, 12), fg=WHITE, bg=GREEN, justify="left", wraplength=700).pack(padx=30) # Warp length is to lengthen the line to that length
    makebutton(root, "Back", mainmenu).pack(pady=24)

def historian():
    """Shows all of the past winners from the history file"""
    screenclean()
    labelling(root, "PAST WINNERS", 32, GOLD, True).pack(pady=(30, 10))
    lines = history()
    if len(lines) == 0: # In case no one has won before
        labelling(root, "No games played yet!", 16).pack(pady=20)
    else: # Shows the past 15 winners
        labelling(root, "\n".join(lines[-15:]), 13).pack(pady=10)
    makebutton(root, "Back", mainmenu).pack(pady=24)

def setup():
    """Asks how many people are playing."""
    screenclean()
    stopmenusong()
    songs("PreroundMusic.wav")
    labelling(root, "HOW MANY PEOPLE ARE PLAYING?", 24, GOLD, True).pack(pady=(100, 16))
    ui["users"] = tk.Entry(root, font=(FONT, 20), width=6, justify="center")
    ui["users"].pack(pady=10)
    ui["users"].focus_set() # Sets the cursor in there
    ui["warn"] = labelling(root, "", 14, WHITE)
    ui["warn"].pack(pady=8)
    makebutton(root, "Start Game", startchecker).pack(pady=10)
    makebutton(root, "Back", mainmenu).pack(pady=6)

def naming(users):
    """Allows players to type in their names"""
    screenclean()
    showquitting()
    labelling(root, "Enter your names", 28, GOLD, True).pack(pady=(30, 10))
    ui["named"] = []
    for playernum in range(1, users + 1): # One row per player
        row = tk.Frame(root, bg=GREEN)
        row.pack(pady=4)
        labelling(row, f"Player {playernum}:", 14).pack(side="left", padx=8)
        box = tk.Entry(row, font=(FONT, 14), width=18)
        box.pack(side="left")
        ui["named"].append(box) # Saves the name
    ui["named"][0].focus_set() # Puts the cursor in the first box
    makebutton(root, "Start Game", lambda: namesclicked(users)).pack(pady=16)
    makebutton(root, "Back", setup).pack()

def namesclicked(users):
    """Saves each name, and for each one not typed in, they become player #. Starts the game right after too"""
    names.clear()
    for i in range(users):
        typed = ui["named"][i].get().strip()[:12] # Removes extra spaces and keeps the name at most 12 characters long
        if typed == "":
            typed = f"Player {i + 1}" # Gives a player number as a default to a blank text box
        if typed in names.values():
            typed = f"{typed} {i + 1}" # Same here
        names[i + 1] = typed
    startgame(users)

def startchecker():
    """Checks the number of players and start the game."""
    text = ui["users"].get().strip()
    if text.isdigit() == False or int(text) < 2: # Makes sure the user has friends
        ui["warn"].config(text="This isn't Solitaire go find some friends. Now how many people are playing?")
    elif int(text) > 11: # NFL Rulebook says so
        ui["warn"].config(text="Only 11 players on the field at a time.")
    else:
        naming(int(text))
mainmenu() # Keys in the ignition
root.mainloop()