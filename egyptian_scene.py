from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
import math
import random

# ============================================================
#  Egyptian Scene - Computer Graphics Course Project
#
#  Member 1 : draw_camel / draw_leg / draw_caravan
#  Member 2 : draw_river / draw_boat
#  Member 3 : draw_pyramids / draw_desert / draw_palms
#  Member 4 : draw_sky / draw_stars / draw_sun / draw_moon / draw_clouds
#  Member 5 : main / timer / keyboard / mouse / draw_text / display
#
#  Controls:
#    SPACE = pause / play        + / -  or  UP / DOWN = speed
#    A = toggle auto day/night   D or left click = jump next phase
#    LEFT / RIGHT arrows = camel direction
#    B or right click = reverse boat
#    R = reset      ESC = exit
# ============================================================

WINDOW_Width = 1000
WINDOW_Height = 600
RIVER_TOP = 140  # the river ends here, the bank starts

# ---------------- global variables ----------------
time_now = 0.0  # animation clock
walk = 0.0  # camel walking phase
speed = 1.0  # user speed
paused = False
auto_cycle = True  # automatic real-life day/night progression
cycle_angle = 0.0  # continuous angle: 0 = day, pi = night, 2*pi = day
is_night = False  # True when day_phase >= 0.5
day_phase = 0.0  # 0 = day, 0.5 = sunset/sunrise, 1 = night

camel_x = 350.0
camel_dir = 1.0  # 1 = right, -1 = left
boat_x = 250.0
boat_dir = 1.0

light = [1.0, 1.0, 1.0]  # color tint of the time of day

# stars (random but fixed positions)
random.seed(7)
stars = [
    (
        random.uniform(0, WINDOW_Width),
        random.uniform(320, WINDOW_Height),
        random.uniform(0, 6.28),
    )
    for i in range(80)
]

# clouds: [x, y, size]
clouds = [[100, 480, 1.0], [380, 530, 1.3], [650, 450, 0.8], [900, 505, 1.1]]


# ---------------- helper functions ----------------
def lerp(a, b, t):
    return a + (b - a) * t


def clamp01(v):
    return max(0.0, min(1.0, v))


def mix3(p, a, b, c):
    """p = 0 -> color a, p = 0.5 -> color b, p = 1 -> color c"""
    result = []
    for i in range(3):
        if p < 0.5:
            result.append(lerp(a[i], b[i], p / 0.5))
        else:
            result.append(lerp(b[i], c[i], (p - 0.5) / 0.5))
    return result


def update_light():
    global light
    day = (1.0, 1.0, 1.0)
    sunset = (1.0, 0.78, 0.65)
    night = (0.32, 0.38, 0.6)
    light = mix3(day_phase, day, sunset, night)


def set_color(r, g, b):
    """Color affected by the time of day"""
    glColor3f(r * light[0], g * light[1], b * light[2])


def draw_quad(x1, y1, x2, y2, x3, y3, x4, y4):
    glBegin(GL_QUADS)
    glVertex2f(x1, y1)
    glVertex2f(x2, y2)
    glVertex2f(x3, y3)
    glVertex2f(x4, y4)
    glEnd()


def draw_circle(cx, cy, r, num_segments=40):
    """Filled circle using triangle fan"""
    glBegin(GL_TRIANGLE_FAN)
    glVertex2f(cx, cy)
    for i in range(num_segments + 1):
        angle = 2 * math.pi * i / num_segments
        glVertex2f(cx + r * math.cos(angle), cy + r * math.sin(angle))
    glEnd()


def draw_half_ellipse(cx, cy, rx, ry, num_segments=24):
    glBegin(GL_TRIANGLE_FAN)
    glVertex2f(cx, cy)
    for i in range(num_segments + 1):
        angle = math.pi * i / num_segments
        glVertex2f(cx + rx * math.cos(angle), cy + ry * math.sin(angle))
    glEnd()


def draw_glow(cx, cy, r, color, alpha):
    """Soft glow: opaque in the center, transparent at the edge"""
    glBegin(GL_TRIANGLE_FAN)
    glColor4f(color[0], color[1], color[2], alpha)
    glVertex2f(cx, cy)
    glColor4f(color[0], color[1], color[2], 0.0)
    for i in range(41):
        angle = 2 * math.pi * i / 40
        glVertex2f(cx + r * math.cos(angle), cy + r * math.sin(angle))
    glEnd()


# ============================================================
#  Member 4 : sky, stars, sun, moon, clouds
# ============================================================
def draw_sky():
    top = mix3(day_phase, (0.20, 0.50, 0.95), (0.35, 0.25, 0.55), (0.02, 0.03, 0.12))
    horizon = mix3(
        day_phase, (0.80, 0.92, 1.00), (1.00, 0.60, 0.25), (0.10, 0.13, 0.32)
    )

    glBegin(GL_QUADS)  # smooth shading: different color per vertex
    glColor3f(*horizon)
    glVertex2f(0, 200)
    glVertex2f(WINDOW_Width, 200)
    glColor3f(*top)
    glVertex2f(WINDOW_Width, WINDOW_Height)
    glVertex2f(0, WINDOW_Height)
    glEnd()


def draw_stars():
    alpha = clamp01((day_phase - 0.5) * 2)
    if alpha <= 0:
        return
    glPointSize(2.5)
    glBegin(GL_POINTS)
    for x, y, ph in stars:
        twinkle = 0.6 + 0.4 * math.sin(time_now * 3 + ph)
        glColor4f(1.0, 1.0, 0.9, alpha * twinkle)
        glVertex2f(x, y)
    glEnd()


def draw_sun():
    # The cycle starts at noon. The sun rises at 3*pi/2, crosses overhead,
    # then sets at pi/2, moving from the right (east) to the left (west).
    if math.cos(cycle_angle) <= 0:
        return
    if cycle_angle >= 1.5 * math.pi:
        progress = (cycle_angle - 1.5 * math.pi) / math.pi
    else:
        progress = (cycle_angle + 0.5 * math.pi) / math.pi
    angle = math.pi * progress
    sx = WINDOW_Width / 2 + 440 * math.cos(angle)
    sy = 205 + 255 * math.sin(angle)
    warmth = abs(math.cos(angle))
    color = (1.0, lerp(0.62, 0.95, 1.0 - warmth), lerp(0.22, 0.55, 1.0 - warmth))

    draw_glow(sx, sy, 110, color, 0.42)

    glColor3f(*color)
    glLineWidth(2.0)
    for i in range(12):  # rotating rays
        glPushMatrix()
        glTranslatef(sx, sy, 0)
        glRotatef(time_now * 10 + i * 30, 0, 0, 1)
        glBegin(GL_LINES)
        glVertex2f(48, 0)
        glVertex2f(72, 0)
        glEnd()
        glPopMatrix()
    draw_circle(sx, sy, 40)


def draw_moon():
    # The moon rises at dusk on the east (right) and sets at dawn on the
    # west (left), following the night half of the sky rotation.
    if math.cos(cycle_angle) >= 0:
        return
    progress = (cycle_angle - 0.5 * math.pi) / math.pi
    angle = math.pi * progress
    mx = WINDOW_Width / 2 + 440 * math.cos(angle)
    my = 205 + 255 * math.sin(angle)
    visibility = math.sin(angle) ** 0.35

    draw_glow(mx, my, 85, (0.8, 0.85, 1.0), 0.35 * visibility)
    glColor3f(lerp(0.5, 0.95, visibility), lerp(0.55, 0.95, visibility), 0.85)
    draw_circle(mx, my, 34)
    glColor3f(0.68, 0.70, 0.76)  # craters
    draw_circle(mx - 10, my + 8, 7)
    draw_circle(mx + 11, my - 6, 5)
    draw_circle(mx + 2, my + 16, 4)


def draw_cloud(x, y, s):
    glPushMatrix()
    glTranslatef(x, y, 0)
    glScalef(s, s, 1)
    set_color(1.0, 1.0, 1.0)
    draw_circle(0, 0, 22)
    draw_circle(25, 8, 28)
    draw_circle(55, 0, 22)
    draw_circle(28, -8, 24)
    glPopMatrix()


def draw_clouds():
    for c in clouds:
        draw_cloud(c[0], c[1], c[2])


# ============================================================
#  Member 3 : pyramids, desert, palm trees
# ============================================================
def draw_pyramid(x, y, w, h):
    glBegin(GL_TRIANGLES)
    # lit face (left)
    set_color(0.93, 0.78, 0.40)
    glVertex2f(x - w / 2, y)
    set_color(0.99, 0.87, 0.52)
    glVertex2f(x, y + h)
    set_color(0.90, 0.74, 0.38)
    glVertex2f(x + w * 0.10, y)
    # shaded face (right)
    set_color(0.80, 0.62, 0.28)
    glVertex2f(x, y + h)
    set_color(0.70, 0.52, 0.22)
    glVertex2f(x + w * 0.10, y)
    set_color(0.68, 0.50, 0.20)
    glVertex2f(x + w / 2, y)
    glEnd()

    # stone lines
    glLineWidth(1.0)
    glColor4f(0.45, 0.30, 0.08, 0.35)
    glBegin(GL_LINES)
    for j in range(1, 6):
        f = j / 6.0
        half = (w / 2) * (1 - f)
        glVertex2f(x - half, y + h * f)
        glVertex2f(x + half, y + h * f)
    glEnd()


def draw_pyramids():
    draw_pyramid(240, 245, 230, 170)
    draw_pyramid(680, 245, 150, 110)
    draw_pyramid(470, 245, 320, 240)  # the biggest one is drawn last


def dune_y(x):
    return 268 + 14 * math.sin(x * 0.012) + 8 * math.sin(x * 0.031 + 1)


def draw_desert():
    # sand: many quads under a wavy line
    glBegin(GL_QUADS)
    for x in range(0, WINDOW_Width, 20):
        set_color(0.84, 0.63, 0.28)
        glVertex2f(x, RIVER_TOP)
        glVertex2f(x + 20, RIVER_TOP)
        set_color(0.97, 0.83, 0.50)
        glVertex2f(x + 20, dune_y(x + 20))
        glVertex2f(x, dune_y(x))
    glEnd()

    # green river bank
    glBegin(GL_QUADS)
    set_color(0.28, 0.55, 0.22)
    glVertex2f(0, RIVER_TOP)
    glVertex2f(WINDOW_Width, RIVER_TOP)
    set_color(0.45, 0.70, 0.30)
    glVertex2f(WINDOW_Width, RIVER_TOP + 9)
    glVertex2f(0, RIVER_TOP + 9)
    glEnd()


def draw_palm(x, y, s, phase):
    glPushMatrix()
    glTranslatef(x, y, 0)
    glScalef(s, s, 1)

    # trunk (two parts)
    set_color(0.42, 0.26, 0.10)
    draw_quad(-7, 0, 7, 0, 5, 60, -5, 60)
    set_color(0.50, 0.32, 0.14)
    draw_quad(-5, 60, 5, 60, 7, 120, -1, 120)

    # leaves (children of the trunk top)
    glPushMatrix()
    glTranslatef(3, 120, 0)
    angles = [-15, 25, 65, 115, 155, 195]
    for i in range(6):
        glPushMatrix()
        glRotatef(angles[i] + 4 * math.sin(time_now * 1.5 + phase + i), 0, 0, 1)
        glBegin(GL_TRIANGLES)
        set_color(0.10, 0.40, 0.12)
        glVertex2f(0, 0)
        set_color(0.30, 0.70, 0.25)
        glVertex2f(58, 9)
        set_color(0.20, 0.55, 0.18)
        glVertex2f(58, -9)
        glEnd()
        glPopMatrix()
    set_color(0.35, 0.20, 0.08)  # dates
    draw_circle(-5, -6, 5)
    draw_circle(6, -8, 5)
    glPopMatrix()

    glPopMatrix()


def draw_palms():
    draw_palm(70, RIVER_TOP + 5, 1.0, 0.0)
    draw_palm(135, RIVER_TOP + 5, 0.8, 1.3)


def draw_egyptian_flag():
    """Draw Egypt's red, white and black flag with a small golden eagle."""
    pole_x, pole_bottom, pole_top = 850, 150, 390

    # Flagpole and a small base.
    set_color(0.38, 0.25, 0.12)
    glLineWidth(5)
    glBegin(GL_LINES)
    glVertex2f(pole_x, pole_bottom)
    glVertex2f(pole_x, pole_top)
    glEnd()
    draw_quad(
        pole_x - 15,
        pole_bottom,
        pole_x + 15,
        pole_bottom,
        pole_x + 9,
        pole_bottom + 7,
        pole_x - 9,
        pole_bottom + 7,
    )

    # Three equal horizontal bands.
    flag_left, flag_right = pole_x + 3, pole_x + 108
    band_h = 24
    set_color(0.80, 0.08, 0.12)
    draw_quad(
        flag_left,
        pole_top - band_h,
        flag_right,
        pole_top - band_h,
        flag_right,
        pole_top,
        flag_left,
        pole_top,
    )
    set_color(0.96, 0.94, 0.86)
    draw_quad(
        flag_left,
        pole_top - 2 * band_h,
        flag_right,
        pole_top - 2 * band_h,
        flag_right,
        pole_top - band_h,
        flag_left,
        pole_top - band_h,
    )
    set_color(0.08, 0.08, 0.10)
    draw_quad(
        flag_left,
        pole_top - 3 * band_h,
        flag_right,
        pole_top - 3 * band_h,
        flag_right,
        pole_top - 2 * band_h,
        flag_left,
        pole_top - 2 * band_h,
    )

    # Simple gold eagle silhouette in the center of the white band.
    set_color(0.78, 0.58, 0.16)
    glBegin(GL_POLYGON)
    glVertex2f(884, 359)
    glVertex2f(873, 366)
    glVertex2f(885, 366)
    glVertex2f(891, 372)
    glVertex2f(897, 366)
    glVertex2f(909, 366)
    glVertex2f(898, 359)
    glVertex2f(902, 352)
    glVertex2f(896, 354)
    glVertex2f(891, 349)
    glVertex2f(886, 354)
    glVertex2f(880, 352)
    glEnd()


# ============================================================
#  Member 2 : river and boat
# ============================================================
def draw_river():
    glBegin(GL_QUADS)
    set_color(0.08, 0.35, 0.65)
    glVertex2f(0, 0)
    glVertex2f(WINDOW_Width, 0)
    set_color(0.30, 0.65, 0.90)
    glVertex2f(WINDOW_Width, RIVER_TOP)
    glVertex2f(0, RIVER_TOP)
    glEnd()

    # moving waves
    glLineWidth(1.5)
    set_color(0.80, 0.92, 1.0)
    for row in range(5):
        y = 12 + row * 26
        glBegin(GL_LINE_STRIP)
        for x in range(0, WINDOW_Width + 1, 10):
            glVertex2f(x, y + 3 * math.sin(x * 0.04 + time_now * 2 + row))
        glEnd()


def draw_boat():
    glPushMatrix()
    glTranslatef(boat_x, 75 + 4 * math.sin(time_now * 1.5), 0)
    glRotatef(3 * math.sin(time_now * 1.2), 0, 0, 1)
    glScalef(boat_dir, 1, 1)

    # hull
    glBegin(GL_QUADS)
    set_color(0.35, 0.18, 0.07)
    glVertex2f(-60, 0)
    glVertex2f(60, 0)
    set_color(0.60, 0.35, 0.15)
    glVertex2f(85, 28)
    glVertex2f(-85, 28)
    glEnd()

    # golden line on the deck
    set_color(0.95, 0.78, 0.20)
    draw_quad(-85, 28, 85, 28, 85, 33, -85, 33)

    # front and back of the boat
    set_color(0.60, 0.35, 0.15)
    glBegin(GL_TRIANGLES)
    glVertex2f(85, 28)
    glVertex2f(102, 52)
    glVertex2f(78, 33)
    glVertex2f(-85, 28)
    glVertex2f(-98, 46)
    glVertex2f(-78, 33)
    glEnd()

    # cabin
    set_color(0.80, 0.60, 0.30)
    draw_quad(-60, 33, -25, 33, -25, 58, -60, 58)
    set_color(0.55, 0.15, 0.12)
    glBegin(GL_TRIANGLES)
    glVertex2f(-65, 58)
    glVertex2f(-20, 58)
    glVertex2f(-42, 72)
    glEnd()

    # mast
    set_color(0.30, 0.17, 0.08)
    draw_quad(-3, 33, 3, 33, 3, 135, -3, 135)

    # sail (child)
    glPushMatrix()
    glTranslatef(0, 128, 0)
    glRotatef(3 * math.sin(time_now * 2), 0, 0, 1)
    set_color(0.30, 0.17, 0.08)
    draw_quad(0, 0, 72, 0, 72, 4, 0, 4)  # top beam
    set_color(0.98, 0.95, 0.85)
    draw_quad(0, 0, 66, 0, 56, -80, 0, -80)  # sail
    set_color(0.75, 0.15, 0.15)
    draw_quad(0, -30, 62, -30, 60, -40, 0, -40)  # red stripe
    set_color(0.15, 0.35, 0.70)
    draw_quad(0, -48, 59, -48, 57, -56, 0, -56)  # blue stripe
    glPopMatrix()

    # water in front of the bottom of the boat (transparent)
    glColor4f(0.20, 0.50, 0.80, 0.55)
    draw_quad(-95, -8, 95, -8, 95, 9, -95, 9)

    glPopMatrix()


# ============================================================
#  Member 1 : camel
# ============================================================
def draw_leg(hip_x, phase, shade):
    swing = 25 * math.sin(phase)
    knee = -35 * max(0.0, math.cos(phase))

    glPushMatrix()
    glTranslatef(hip_x, 5, 0)
    glRotatef(swing, 0, 0, 1)  # hip joint
    set_color(0.72 * shade, 0.52 * shade, 0.28 * shade)
    draw_quad(-6, 0, 6, 0, 4.5, -34, -4.5, -34)  # upper leg

    glTranslatef(0, -34, 0)
    glRotatef(knee, 0, 0, 1)  # knee joint
    draw_quad(-4.5, 0, 4.5, 0, 3.5, -32, -3.5, -32)  # lower leg
    set_color(0.25, 0.17, 0.10)
    draw_quad(-4.5, -32, 5.5, -32, 5.5, -37, -4.5, -37)  # hoof
    glPopMatrix()


def draw_camel(walk_phase):
    bob = 2.5 * abs(math.sin(walk_phase))

    glPushMatrix()
    glTranslatef(0, bob, 0)

    # far legs (darker)
    draw_leg(-32, walk_phase + math.pi, 0.75)
    draw_leg(34, walk_phase, 0.75)

    # tail
    glPushMatrix()
    glTranslatef(-52, 32, 0)
    glRotatef(10 * math.sin(time_now * 3), 0, 0, 1)
    set_color(0.60, 0.42, 0.22)
    glBegin(GL_TRIANGLES)
    glVertex2f(0, 0)
    glVertex2f(0, -6)
    glVertex2f(-12, -26)
    glEnd()
    glPopMatrix()

    # body
    set_color(0.78, 0.58, 0.32)
    glBegin(GL_POLYGON)
    glVertex2f(-50, 0)
    glVertex2f(50, 0)
    glVertex2f(55, 30)
    glVertex2f(40, 45)
    glVertex2f(-40, 45)
    glVertex2f(-55, 30)
    glEnd()

    # hump
    set_color(0.74, 0.54, 0.29)
    draw_half_ellipse(-2, 44, 22, 24)

    # red blanket
    set_color(0.75, 0.15, 0.15)
    draw_quad(-28, 42, 28, 42, 31, 14, -31, 14)
    set_color(0.95, 0.80, 0.20)
    draw_quad(-30, 22, 30, 22, 31, 14, -31, 14)

    # near legs
    draw_leg(-32, walk_phase, 1.0)
    draw_leg(34, walk_phase + math.pi, 1.0)

    # neck
    glPushMatrix()
    glTranslatef(42, 38, 0)
    glRotatef(-30 + 3 * math.sin(walk_phase), 0, 0, 1)
    set_color(0.76, 0.56, 0.30)
    draw_quad(-9, 0, 9, 0, 6, 55, -6, 55)

    # head (child of the neck)
    glPushMatrix()
    glTranslatef(0, 55, 0)
    glRotatef(30 + 4 * math.sin(walk_phase * 2), 0, 0, 1)
    set_color(0.80, 0.60, 0.34)
    glBegin(GL_POLYGON)
    glVertex2f(-8, -6)
    glVertex2f(22, -8)
    glVertex2f(24, 0)
    glVertex2f(14, 8)
    glVertex2f(-6, 8)
    glEnd()

    set_color(0.55, 0.38, 0.20)  # ear
    glBegin(GL_TRIANGLES)
    glVertex2f(-4, 8)
    glVertex2f(4, 8)
    glVertex2f(-2, 18)
    glEnd()

    glColor3f(0.0, 0.0, 0.0)  # eye
    glPointSize(4.0)
    glBegin(GL_POINTS)
    glVertex2f(8, 3)
    glEnd()

    glLineWidth(1.5)  # mouth
    glBegin(GL_LINES)
    glVertex2f(8, -3)
    glVertex2f(23, -3)
    glEnd()
    glPopMatrix()  # end head
    glPopMatrix()  # end neck

    glPopMatrix()  # end body


def draw_caravan():
    for i in range(2):
        s = 1.1 if i == 0 else 0.98
        x = camel_x - camel_dir * 190 * i
        ground_y = dune_y(x) + 4
        y = ground_y + 66 * s
        glPushMatrix()
        glTranslatef(x, y, 0)
        glScalef(camel_dir * s, s, 1)
        draw_camel(walk + i * 1.3)
        glPopMatrix()


# ============================================================
#  Member 5 : text, display, input, timer, main
# ============================================================
def draw_text(x, y, text):
    glRasterPos2f(x, y)
    for ch in text:
        glutBitmapCharacter(GLUT_BITMAP_HELVETICA_12, ord(ch))


def get_time_label():
    """Returns human-readable time of day based on cycle_angle and day_phase."""
    if day_phase < 0.25:
        return "Day"
    elif day_phase > 0.75:
        return "Night"
    # Between 0.25 and 0.75: check whether cycle_angle is heading toward night or day
    return "Sunset" if math.sin(cycle_angle) >= 0 else "Sunrise"


def draw_instructions():
    glColor4f(0.0, 0.0, 0.0, 0.45)
    draw_quad(
        8,
        WINDOW_Height - 8,
        430,
        WINDOW_Height - 8,
        430,
        WINDOW_Height - 112,
        8,
        WINDOW_Height - 112,
    )

    glColor3f(1.0, 1.0, 1.0)
    state = "PAUSED" if paused else "PLAYING"
    auto_str = "AUTO" if auto_cycle else "MANUAL"
    when = get_time_label()
    draw_text(
        16,
        WINDOW_Height - 26,
        "Speed: %.2fx [%s]  |  %s (%s)" % (speed, state, when, auto_str),
    )
    draw_text(16, WINDOW_Height - 44, "SPACE: pause/play     + / - : speed")
    draw_text(
        16, WINDOW_Height - 60, "A: auto cycle on/off  |  D / Left click: next phase"
    )
    draw_text(16, WINDOW_Height - 76, "Left/Right arrows: camel direction")
    draw_text(
        16, WINDOW_Height - 92, "B or Right click: reverse boat   R: reset   ESC: exit"
    )


def display():
    glClear(GL_COLOR_BUFFER_BIT)
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()

    draw_sky()
    draw_stars()
    draw_moon()
    draw_sun()
    draw_clouds()
    draw_pyramids()
    draw_desert()
    draw_river()
    draw_egyptian_flag()
    draw_palms()
    draw_caravan()
    draw_boat()
    draw_instructions()

    glutSwapBuffers()  # double buffering


def reset_scene():
    global time_now, walk, speed, paused, auto_cycle, cycle_angle, is_night, day_phase
    global camel_x, camel_dir, boat_x, boat_dir
    time_now = 0.0
    walk = 0.0
    speed = 1.0
    paused = False
    auto_cycle = True
    cycle_angle = 0.0
    is_night = False
    day_phase = 0.0
    camel_x = 350.0
    camel_dir = 1.0
    boat_x = 250.0
    boat_dir = 1.0


def timer(value):
    global time_now, walk, camel_x, boat_x, cycle_angle, day_phase, is_night

    if not paused:
        dt = 0.016 * speed
        time_now += dt
        walk += dt * 5

        # camels
        camel_x += camel_dir * 60 * dt
        if camel_x > WINDOW_Width + 450:
            camel_x = -250
        if camel_x < -450:
            camel_x = WINDOW_Width + 250

        # boat
        boat_x += boat_dir * 70 * dt
        if boat_x > WINDOW_Width + 130:
            boat_x = -130
        if boat_x < -130:
            boat_x = WINDOW_Width + 130

        # clouds
        for i in range(len(clouds)):
            clouds[i][0] += (8 + 4 * i) * dt
            if clouds[i][0] > WINDOW_Width + 90:
                clouds[i][0] = -90

        # automatic continuous day/night cycle (full cycle ~28s at 1.0x speed)
        if auto_cycle:
            cycle_angle = (cycle_angle + 0.22 * dt) % (2.0 * math.pi)
            day_phase = 0.5 * (1.0 - math.cos(cycle_angle))
            is_night = day_phase >= 0.5

    update_light()
    glutPostRedisplay()
    glutTimerFunc(16, timer, 0)


def advance_day_phase():
    """Steps forward by 90 degrees (Day -> Sunset -> Night -> Sunrise)."""
    global cycle_angle, day_phase, is_night
    cycle_angle = (cycle_angle + math.pi * 0.5) % (2.0 * math.pi)
    day_phase = 0.5 * (1.0 - math.cos(cycle_angle))
    is_night = day_phase >= 0.5


def keyboard(key, x, y):
    global paused, speed, auto_cycle, boat_dir
    key = key.decode("utf-8")

    if key == "\x1b":  # ESC
        glutLeaveMainLoop()
    elif key == " ":
        paused = not paused
    elif key == "+" or key == "=":
        speed = min(3.0, speed + 0.25)
    elif key == "-":
        speed = max(0.25, speed - 0.25)
    elif key in ("a", "A"):
        auto_cycle = not auto_cycle
    elif key in ("d", "D"):
        advance_day_phase()
    elif key in ("b", "B"):
        boat_dir = -boat_dir
    elif key in ("r", "R"):
        reset_scene()


def special_keys(key, x, y):
    global camel_dir, speed

    if key == GLUT_KEY_LEFT:
        camel_dir = -1.0
    elif key == GLUT_KEY_RIGHT:
        camel_dir = 1.0
    elif key == GLUT_KEY_UP:
        speed = min(3.0, speed + 0.25)
    elif key == GLUT_KEY_DOWN:
        speed = max(0.25, speed - 0.25)


def mouse(button, state, x, y):
    global boat_dir

    if state == GLUT_DOWN:
        if button == GLUT_LEFT_BUTTON:
            advance_day_phase()
        elif button == GLUT_RIGHT_BUTTON:
            boat_dir = -boat_dir


def init():
    glClearColor(0.0, 0.0, 0.0, 1.0)

    # transparency (used for stars, glow and the water on the boat)
    glEnable(GL_BLEND)
    glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)

    # 2D orthographic projection
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluOrtho2D(0, WINDOW_Width, 0, WINDOW_Height)
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()

    update_light()


def main():
    glutInit()
    glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB)
    glutInitWindowSize(WINDOW_Width, WINDOW_Height)
    glutInitWindowPosition(100, 60)
    glutCreateWindow(b"Egyptian Scene")

    init()
    glutDisplayFunc(display)
    glutKeyboardFunc(keyboard)
    glutSpecialFunc(special_keys)
    glutMouseFunc(mouse)
    glutTimerFunc(16, timer, 0)

    glutMainLoop()


if __name__ == "__main__":
    main()
