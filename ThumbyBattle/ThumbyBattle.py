print("FILE: Starting ThumbyBattle.py")
print("LOADED: ThumbyBattle.py Started")
import time
print("LOADED: Time Imported")
import thumby
print("LOADED: Thumby Imported")
import sys
print("LOADED: Sys Imported")
sys.path.insert(0, '/Games/ThumbyBattle')
import engine
print("LOADED: Engine Imported")
from sprites import *
print("LOADED: Sprites Imported")

GROUND_COLOR = 3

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
        exclude = ((-self.wheelSize, self.wheelSize), (self.wheelSize, -self.wheelSize), (-self.wheelSize, self.wheelSize), (self.wheelSize, self.wheelSize))
        for x in range(-self.wheelSize, self.wheelSize+1):
            for y in range(-self.wheelSize, self.wheelSize+1):
                if (x, y) in exclude: pass
                print(position)
                if terrain.surface.pixel(round(position[0] + x), round(position[1] + y)) == GROUND_COLOR:
                    return True
        return False
        
    def step(self, terrain):
        collide = self.isCollision(self.position, terrain)
        if collide:
            self.position[1] -= 1
        else:
            adjustedPosition = self.position.copy()
            adjustedPosition[1] += 1
            collide = self.isCollision(self.position, terrain)
            if not collide:
                self.position[1] += 1

        return self.position

#surface.fill(2)
#print(buffer)



screen = engine.Screen()

terrain = engine.Surface(40, 72)
terrain.surface.fill_rect(0, 20, 72, 20, GROUND_COLOR)

tankRect = tank_1.rect
tankRect.pos = (10, 10)
tankCollider = TankPhysics(tankRect.center, 2, None, None, None)

thumby.audio.playBlocking(1000, 100)
thumby.audio.playBlocking(1500, 100)
thumby.audio.playBlocking(2000, 100)
while True:
    t0 = time.ticks_ms()   # Get time (ms)

    screen.blit(terrain)

    tankCollider.step(terrain)
    tankRect.center = tankCollider.position
    screen.blit(tank_1, round(tankCollider.position[0]), round(tankCollider.position[1]))

    screen.update()