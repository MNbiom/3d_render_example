import pygame
import math
import time

SCREEN_WIDTH = 640
SCREEN_HEIGHT = 640
PIXEL_SIZE = 5
BORDER = False

RENDER_WIDTH = SCREEN_WIDTH // PIXEL_SIZE
RENDER_HEIGHT = SCREEN_HEIGHT // PIXEL_SIZE

screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))

def clear_screen():
    pygame.draw.rect(screen, (0, 0, 0), (0, 0, SCREEN_WIDTH, SCREEN_HEIGHT))

def draw_pixel(v, color = (255, 255, 255)):
    x, y = int(v[0]) * PIXEL_SIZE, int(v[1]) * PIXEL_SIZE
    pygame.draw.rect(screen, color, (x, y, PIXEL_SIZE, PIXEL_SIZE))
    if BORDER:
        pygame.draw.rect(screen, (0, 0, 0), (x, y, PIXEL_SIZE, PIXEL_SIZE), 1)

def sign(x):
        if x>0:
            return 1
        if x < 0:
            return -1
        return 0

def draw_line(v1, v2, color = (255, 255, 255)):
    v1, v2 = (int(v1[0]), int(v1[1])), (int(v2[0]), int(v2[1]))
    x, y = v1
    dx = abs(v2[0] - v1[0])
    dy = abs(v2[1] - v1[1])
    s1 = sign(v2[0] - v1[0])
    s2 = sign(v2[1] - v1[1])

    if dy > dx:
        t = dx
        dx = dy
        dy = t
        interchange = 1
    else:
        interchange = 0

    # Error = dy - (floor(dx / 2))
    Error = 2*dy - dx
    A = 2*dy
    B = 2*dy - 2*dx

    draw_pixel((x, y), color)

    for i in range(0, dx): # dx times
        if Error < 0:
            if interchange:
                y += s2
            else:
                x += s1
            Error += A
        else:
            y += s2
            x += s1
            Error += B
        draw_pixel((x, y), color)

def draw_triangle(v0, v1, v2, color = (255, 255, 255)):
    # sort v0 < v1 < v2
    if v2[1] < v1[1]:
        v1, v2 = v2, v1
    if v1[1] < v0[1]:
        v0, v1 = v1, v0
    if v2[1] < v1[1]:
        v1, v2 = v2, v1

    x0, y0 = math.ceil(v0[0]), math.ceil(v0[1]) #min top
    x1, y1 = math.ceil(v1[0]), math.ceil(v1[1]) #mid
    x2, y2 = math.ceil(v2[0]), math.ceil(v2[1]) #max bottom

    if y2 == y0:
        return
    longStepX = (x2 - x0) / (y2 - y0)
    longX = x0

    if y1 != y0:
        shortStepX = (x1 - x0) / (y1 - y0)
        shortX = x0
        for y in range(y0, y1):
            startX = math.ceil(min(longX, shortX))
            endX = math.ceil(max(longX, shortX))
            for x in range(startX, endX):
                draw_pixel((x, y), color)
            longX += longStepX
            shortX += shortStepX
    if y2 != y1:
        shortStepX = (x2 - x1) / (y2 - y1)
        shortX = x1
        for y in range(y1, y2):
            startX = math.ceil(min(longX, shortX))
            endX = math.ceil(max(longX, shortX))
            for x in range(startX, endX):
                draw_pixel((x, y), color)
            longX += longStepX
            shortX += shortStepX

def draw_triangle_textured_affine(ver0, ver1, ver2, uv0, uv1, uv2, color = (255, 255, 255)):
    textureSize = len(texture)
    # sort ver0 < ver1 < ver2
    if ver2[1] < ver1[1]:
        ver1, ver2 = ver2, ver1
        uv1, uv2 = uv2, uv1
    if ver1[1] < ver0[1]:
        ver0, ver1 = ver1, ver0
        uv0, uv1 = uv1, uv0
    if ver2[1] < ver1[1]:
        ver1, ver2 = ver2, ver1
        uv1, uv2 = uv2, uv1

    x0, y0 = int(ver0[0]), int(ver0[1]) #min top
    x1, y1 = int(ver1[0]), int(ver1[1]) #mid
    x2, y2 = int(ver2[0]), int(ver2[1]) #max bottom

    u0, v0 = uv0
    u1, v1 = uv1
    u2, v2 = uv2

    if y2 == y0:
        return
    longStepX = (x2 - x0) / (y2 - y0)
    longStepU = (u2 - u0) / (y2 - y0)
    longStepV = (v2 - v0) / (y2 - y0)
    longX, longU, longV = x0, u0, v0

    if y1 != y0:
        shortStepX = (x1 - x0) / (y1 - y0)
        shortStepU = (u1 - u0) / (y1 - y0)
        shortStepV = (v1 - v0) / (y1 - y0)
        shortX, shortU, shortV = x0, u0, v0
        for y in range(y0, y1):
            # sort x, u, v depending on if short edge is on the left or on the right
            if longX < shortX:
                startX, endX = int(longX), int(shortX)
                delta = max(0.001, shortX - longX) # prevent division by 0
                du = (shortU - longU)/delta
                dv = (shortV - longV)/delta
                u, v = longU, longV
            else:
                startX, endX = int(shortX), int(longX)
                delta = max(0.001, longX - shortX) # prevent division by 0
                du = (longU - shortU)/delta
                dv = (longV - shortV)/delta
                u, v = shortU, shortV
            for x in range(startX, endX):
                texU = max(0, min(textureSize-1, int(u)))
                texV = max(0, min(textureSize-1, int(v)))
                draw_pixel((x, y), color) if texture[texV][texU] else None
                u += du
                v += dv
            longX += longStepX
            shortX += shortStepX
            longU += longStepU
            shortU += shortStepU
            longV += longStepV
            shortV += shortStepV
    if y2 != y1:
        shortStepX = (x2 - x1) / (y2 - y1)
        shortStepU = (u2 - u1) / (y2 - y1)
        shortStepV = (v2 - v1) / (y2 - y1)
        shortX, shortU, shortV = x1, u1, v1
        for y in range(y1, y2):
            # sort x, u, v depending on if short edge is on the left or on the right
            if longX < shortX:
                startX, endX = int(longX), int(shortX)
                delta = max(0.001, shortX - longX) # prevent division by 0
                du = (shortU - longU)/delta
                dv = (shortV - longV)/delta
                u, v = longU, longV
            else:
                startX, endX = int(shortX), int(longX)
                delta = max(0.001, longX - shortX) # prevent division by 0
                du = (longU - shortU)/delta
                dv = (longV - shortV)/delta
                u, v = shortU, shortV
            for x in range(startX, endX):
                texU = max(0, min(textureSize-1, int(u)))
                texV = max(0, min(textureSize-1, int(v)))
                draw_pixel((x, y), color) if texture[texV][texU] else None
                u += du
                v += dv
            longX += longStepX
            shortX += shortStepX
            longU += longStepU
            shortU += shortStepU
            longV += longStepV
            shortV += shortStepV

def draw_triangle_textured_correct(ver0, ver1, ver2, uv0, uv1, uv2, color = (255, 255, 255)):
    textureSize = len(texture)
    # sort ver0 < ver1 < ver2
    if ver2[1] < ver1[1]:
        ver1, ver2 = ver2, ver1
        uv1, uv2 = uv2, uv1
    if ver1[1] < ver0[1]:
        ver0, ver1 = ver1, ver0
        uv0, uv1 = uv1, uv0
    if ver2[1] < ver1[1]:
        ver1, ver2 = ver2, ver1
        uv1, uv2 = uv2, uv1

    x0, y0, z0 = int(ver0[0]), int(ver0[1]), ver0[2] #min top
    x1, y1, z1 = int(ver1[0]), int(ver1[1]), ver1[2] #mid
    x2, y2, z2 = int(ver2[0]), int(ver2[1]), ver2[2] #max bottom

    u0, v0 = uv0[0]/z0, uv0[1]/z0
    u1, v1 = uv1[0]/z1, uv1[1]/z1
    u2, v2 = uv2[0]/z2, uv2[1]/z2
    w0, w1, w2 = 1/z0, 1/z1, 1/z2 # keep track of 1/z, so that you can later correct uv cords to perspective cords

    if y2 == y0:
        return
    longStepX = (x2 - x0) / (y2 - y0)
    longStepU = (u2 - u0) / (y2 - y0)
    longStepV = (v2 - v0) / (y2 - y0)
    longStepW = (w2 - w0) / (y2 - y0)
    longX, longU, longV, longW = x0, u0, v0, w0

    if y1 != y0:
        shortStepX = (x1 - x0) / (y1 - y0)
        shortStepU = (u1 - u0) / (y1 - y0)
        shortStepV = (v1 - v0) / (y1 - y0)
        shortStepW = (w1 - w0) / (y1 - y0)
        shortX, shortU, shortV, shortW = x0, u0, v0, w0
        for y in range(y0, y1):
            # sort x, u, v depending on if short edge is on the left or on the right
            if longX < shortX:
                startX, endX = int(longX), int(shortX)
                delta = max(0.001, shortX - longX) #prevent division by 0
                dU = (shortU - longU)/delta
                dV = (shortV - longV)/delta
                dW = (shortW - longW)/delta
                u, v, w = longU, longV, longW
            else:
                startX, endX = int(shortX), int(longX)
                delta = max(0.001, longX - shortX) #prevent division by 0
                dU = (longU - shortU)/delta
                dV = (longV - shortV)/delta
                dW = (longW - shortW)/delta
                u, v, w = shortU, shortV, shortW
            for x in range(startX, endX):
                texU = max(0, min(textureSize-1, int(u/w)))
                texV = max(0, min(textureSize-1, int(v/w)))
                draw_pixel((x, y), color) if texture[texV][texU] else None
                u += dU
                v += dV
                w += dW
            longX += longStepX
            shortX += shortStepX
            longU += longStepU
            shortU += shortStepU
            longV += longStepV
            shortV += shortStepV
            longW += longStepW
            shortW += shortStepW
    if y2 != y1:
        shortStepX = (x2 - x1) / (y2 - y1)
        shortStepU = (u2 - u1) / (y2 - y1)
        shortStepV = (v2 - v1) / (y2 - y1)
        shortStepW = (w2 - w1) / (y2 - y1)
        shortX, shortU, shortV, shortW = x1, u1, v1, w1
        for y in range(y1, y2):
            # sort x, u, v depending on if short edge is on the left or on the right
            if longX < shortX:
                startX, endX = int(longX), int(shortX)
                delta = max(0.001, shortX - longX) # prevent division by 0
                dU = (shortU - longU)/delta
                dV = (shortV - longV)/delta
                dW = (shortW - longW)/delta
                u, v, w = longU, longV, longW
            else:
                startX, endX = int(shortX), int(longX)
                delta = max(0.001, longX - shortX) # prevent division by 0
                dU = (longU - shortU)/delta
                dV = (longV - shortV)/delta
                dW = (longW - shortW)/delta
                u, v, w = shortU, shortV, shortW
            for x in range(startX, endX):
                texU = max(0, min(textureSize-1, int(u/w)))
                texV = max(0, min(textureSize-1, int(v/w)))
                draw_pixel((x, y), color) if texture[texV][texU] else None
                u += dU
                v += dV
                w += dW
            longX += longStepX
            shortX += shortStepX
            longU += longStepU
            shortU += shortStepU
            longV += longStepV
            shortV += shortStepV
            longW += longStepW
            shortW += shortStepW

def sin_aprox(x):
    neg = 1
    if x>180:
        neg = -neg
        x -= 180
        if x>180:
            neg = -neg
            x -= 180
    return neg*((4*x)*(180-x))/(40500-(x*(180-x)))

vertices = [
    (-1,-1,-1),
    (-1,-1,1),
    (-1,1,-1),
    (-1,1,1),
    (1,-1,-1),
    (1,-1,1),
    (1,1,-1),
    (1,1,1)
]

verticesRotated = [(0, 0, 0)]*len(vertices)

connections = [
    (0, 1),
    (0, 2),
    (0, 4),
    (6, 2),
    (6, 4),
    (6, 7),
    (5, 1),
    (5, 4),
    (5, 7),
    (3, 1),
    (3, 2),
    (3, 7),
]

texture = [
    [1, 0, 0, 1, 0, 0, 1, 1],
    [0, 1, 0, 1, 0, 0, 1, 1],
    [0, 0, 0, 1, 0, 1, 0, 0],
    [1, 1, 1, 1, 0, 0, 0, 0],
    [0, 0, 0, 0, 1, 1, 1, 1],
    [1, 1, 1, 0, 1, 0, 0, 1],
    [1, 0, 1, 0, 1, 0, 0, 1],
    [1, 1, 1, 0, 1, 1, 1, 1],
]

scale = RENDER_WIDTH
offset = RENDER_WIDTH // 2

cX, cY, cZ = 0, 0, -4

alpha = 0 # rotate along x
beta = 0 # rotate along y
gamma = 0 # rotate along z

while True:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            exit()
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                pygame.quit()
                exit()

    clear_screen()

    #precalculate sin
    sinAlpha = sin_aprox(alpha)
    sinBeta = sin_aprox(beta)
    sinGamma = sin_aprox(gamma)

    #precalculate cos
    cosAlpha = sin_aprox(alpha+90)
    cosBeta = sin_aprox(beta+90)
    cosGamma = sin_aprox(gamma+90)

    XXrotate = cosBeta*cosGamma
    XYrotate = (sinAlpha*sinBeta*cosGamma)-(cosAlpha*sinGamma)
    XZrotate = (cosAlpha*sinBeta*cosGamma)+(sinAlpha*sinGamma)

    YXrotate = cosBeta*sinGamma
    YYrotate = (sinAlpha*sinBeta*sinGamma)+(cosAlpha*cosGamma)
    YZrotate = (cosAlpha*sinBeta*sinGamma)-(sinAlpha*cosGamma)

    ZXrotate = -sinBeta
    ZYrotate = sinAlpha*cosBeta
    ZZrotate = cosAlpha*cosBeta

    #rotate vertices
    for i in range(0, len(vertices)):
        x, y, z = vertices[i]
        rotX = x*XXrotate + y*XYrotate + z*XZrotate
        rotY = x*YXrotate + y*YYrotate + z*YZrotate
        rotZ = x*ZXrotate + y*ZYrotate + z*ZZrotate
        verticesRotated[i] = ((rotX-cX)/(rotZ-cZ))*scale+offset, -((rotY-cY)/(rotZ-cZ))*scale+offset, rotZ - cZ #store rotated vertex, apply scale and offet

    #connect vertices
    for i in range(0, len(connections)):
        draw_line(verticesRotated[connections[i][0]][:2], verticesRotated[connections[i][1]][:2])

    # draw_triangle(verticesRotated[0], verticesRotated[2], verticesRotated[4], (128, 128, 0))
    # draw_triangle(verticesRotated[2], verticesRotated[6], verticesRotated[4], (128, 0, 128))

    # you can try using draw_triangle_textured_affine instead of draw_triangle_textured_correct, bc its easier to understand (it works, but looks off if you are doing perspective projection)
    draw_triangle_textured_correct(verticesRotated[0], verticesRotated[2], verticesRotated[4], (0, 8), (0, 0), (8, 8), (128, 128, 128))
    draw_triangle_textured_correct(verticesRotated[2], verticesRotated[6], verticesRotated[4], (0, 0), (8, 0), (8, 8), (128, 128, 128))
    draw_pixel(verticesRotated[0], (255, 0, 0))
    draw_pixel(verticesRotated[2], (0, 255, 0))
    draw_pixel(verticesRotated[4], (0, 0, 255))
    draw_pixel(verticesRotated[6], (255, 0, 255))

    alpha+=3
    beta+=2
    gamma+=1

    if alpha>=360:
        alpha-=360
    if beta>=360:
        beta-=360
    if gamma>=360:
        gamma-=360

    pygame.display.update()
    time.sleep(0.05)