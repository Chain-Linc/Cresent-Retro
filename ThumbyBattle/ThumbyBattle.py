print("FILE: Starting ThumbyBattle.py")
print("LOADED: ThumbyBattle.py Started")
import random
import math
import time
print("LOADED: Time, Math, Random Imported")
import thumby
import framebuf
print("LOADED: Thumby Imported")
import sys
print("LOADED: Sys Imported")
sys.path.insert(0, '/Games/ThumbyBattle')
import engine
print("LOADED: Engine Imported")
from sprites import *
print("LOADED: Sprites Imported")

t = 0

GROUND_COLOR = 3
TRANSPARENT_COLOR = 4

class TankPhysics:
    def __init__(self, position, wheelSize, offsetsA, offsetsB, rotations):
        # wheel size is diamter of collison diameter entire tank pysiscs system relys on
        # offsetsA, offsetsB are offsets of each forward sprocket has for each frame
        # rotation is the rotation of the tracks has every frame
        # every step it calculates the current wheel collision with ground
        # example center sprocket touching ground = move up one
        # left sprocket touching ground right sprocket not touching ground = turn
        # same for right sprocket
        # if its toggleing left and right it should favor turing upwards
        # if center no touch and left and right touch move up one

        self.position = list(position)
        self.wheelSize = wheelSize
        self.offsetsA = offsetsA
        self.offsetsB = offsetsB
        self.rotations = rotations
        self.currentRotations = 2

    def isCollision(self, position, terrain):
        # checkCollide = ((position[0]-2, position[1]+4), (position[0]-1, position[1]+5), (position[0], position[1]+5), (position[0]+1, position[1]+4))
        checkCollide = ((position[0]-2, position[1]), (position[0]-1, position[1]+1), (position[0], position[1]+1), (position[0]+1, position[1]))
        #print(len(checkCollide))
        for x, y in checkCollide:
            #print(self.position)
            check = (round(x), round(y))
            if terrain.surface.pixel(*check) == GROUND_COLOR:
                return True  
            frontSurface.surface.pixel(*check, 2)
        return False
        
    def step(self, terrain):
        collide = self.isCollision(self.position, terrain)
        if collide:
            self.position[1] -= 1
        else:
            collide = self.isCollision((self.position[0], self.position[1]+1), terrain)
            if not collide:
                self.position[1] += 1

        return self.position


def terrainGenerator(width, height, smoothSteps, smoothAmount, startHeight=None, endHeight=None):
    points = []
    
    for i in range(0, width):
        points.append(random.randint(0, height-1))

    for i in range(0, smoothSteps):
        newPoints = []
        for j in range(0, width):
            points2Smooth = []
            if j-smoothAmount < 0:
                if startHeight is not None:
                    points2Smooth = [startHeight] * (smoothAmount - j) + points[0:j+smoothAmount]
                else:
                    points2Smooth = points[0:j+smoothAmount]
            elif j+smoothAmount > width:
                if endHeight is not None:
                    points2Smooth = points[j-smoothAmount:width] + [endHeight] * (smoothAmount - (width - j))
                else:
                    points2Smooth = points[j-smoothAmount:width]
            else:
                points2Smooth = points[j-smoothAmount:j+smoothAmount]

            newPoints.append(sum(points2Smooth)/len(points2Smooth))
            
        points = newPoints.copy()
    terrainSuffaceBuffer = bytearray((width * height) // 2)
    terrainSurface = framebuf.FrameBuffer(terrainSuffaceBuffer, width, height, framebuf.GS4_HMSB)
    for x, h in enumerate(points):
        terrainSurface.surface.vline(x, round(h), height-round(h), GROUND_COLOR)

    return terrainSurface

inputKeyLast = [0, 0, 0, 0, 0, 0]
buttonsLetter = ("A", "B", "U", "D", "L", "R")
buttons = (thumby.buttonA, thumby.buttonB, thumby.buttonU, thumby.buttonD, thumby.buttonL, thumby.buttonR)

def inputKeyRate(key, rate):
    if key in buttonsLetter:
        buttonIndex = buttonsLetter.index(key)
        button = buttons[buttonIndex]
        if button.pressed():
            if inputKeyLast[buttonIndex]+rate < t:
                inputKeyLast[buttonIndex] = t
                return True

    return False

timeLast = 0
def timeInspect(textPrint):
    global timeLast
    timeNow = time.ticks_ms()
    timeDiff = timeNow - timeLast
    print(textPrint + str(timeDiff))
    timeLast = timeNow

screen = engine.Screen()

terrainSmoothSteps = 2
terrainSmoothAmount = 4
terrain = terrainGenerator(72, 40, terrainSmoothSteps, terrainSmoothAmount, 40, 0)

frontSurface = engine.Surface(72, 40)

tankRect = tank_1.rect.copy()
tankRect.pos = (0, 0)
#print(tankRect.center)
tankCollider = TankPhysics(tankRect.center, 2, None, None, None)

thumby.audio.playBlocking(1000, 100)
thumby.audio.playBlocking(1500, 100)
thumby.audio.playBlocking(2000, 100)

while True:
    t = time.ticks_ms()   # Get time (ms)

    timeLast = t
    timeInspect("Start")

    frontSurface.surface.fill(TRANSPARENT_COLOR)
    timeInspect("Front Surface Fill")
    
    #print(tankCollider.position)
    if inputKeyRate("R", 100):
        tankCollider.position[0] += 1
        tank.frame += 1
    if inputKeyRate("L", 100):
        tankCollider.position[0] -= 1
        tank.frame -= 1

    if inputKeyRate("U", 400):
        terrainSmoothSteps += 1
        terrain = terrainGenerator(72, 40, terrainSmoothSteps, terrainSmoothAmount, 40, 0)
    if inputKeyRate("D", 400):
        terrainSmoothSteps -= 1
        terrain = terrainGenerator(72, 40, terrainSmoothSteps, terrainSmoothAmount, 40, 0)

    timeInspect("Input")

    screen.surface.blit(terrain)

    timeInspect("Terrain Blit")

    tankCollider.step(terrain)
    timeInspect("Tank Step")

    tankRect.center = tankCollider.position

    screen.blit(tank.surface, round(tankRect.x), round(tankRect.y))
    timeInspect("Tank Blit")

    screen.blit(frontSurface, 0, 0)

    timeInspect("Screen Update")
    screen.update()