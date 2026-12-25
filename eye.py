
import cv2
import pygame
import subprocess
import time
import os

# ==================================================
# CONFIGURATION
# ==================================================

VIDEO_PATH = r"eye.mp4"
AUDIO_PATH = r"eye.wav"

COLS = 180
ASCII_CHARS = " .:-=+*#%@"

# Optional additional zoom
ZOOM_X = 1.0
ZOOM_Y = 1.0

SEEK_SECONDS = 5
UI_HEIGHT = 100

# Black-bar detection threshold
BLACK_THRESHOLD = 5
CROP_PADDING = 5

# ==================================================
# INITIALIZATION
# ==================================================

pygame.init()

font = pygame.font.SysFont("Courier New", 10, bold=True)
ui_font = pygame.font.SysFont("Consolas", 16, bold=True)
small_font = pygame.font.SysFont("Consolas", 13)

CELL_W = font.size("A")[0]
CELL_H = font.get_linesize()

if ZOOM_X < 1.0 or ZOOM_Y < 1.0:
    raise ValueError("Zoom values must be at least 1.0.")

cap = cv2.VideoCapture(VIDEO_PATH)

if not cap.isOpened():
    raise RuntimeError("Could not open video file.")

fps = cap.get(cv2.CAP_PROP_FPS)

if not fps or fps <= 0:
    fps = 25

total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
duration = total_frames / fps if total_frames > 0 else 0

ret, first_frame = cap.read()

if not ret:
    raise RuntimeError("Could not read video.")

# ==================================================
# AUTOMATIC BLACK-BAR DETECTION
# ==================================================

def detect_content_bounds(frame):

    gray = cv2.cvtColor(
        frame,
        cv2.COLOR_BGR2GRAY
    )

    row_brightness = gray.mean(axis=1)

    active_rows = [
        i for i, value in enumerate(row_brightness)
        if value > BLACK_THRESHOLD
    ]

    if not active_rows:
        return 0, frame.shape[0]

    top = max(
        0,
        active_rows[0] - CROP_PADDING
    )

    bottom = min(
        frame.shape[0],
        active_rows[-1] + 1 + CROP_PADDING
    )

    return top, bottom


CROP_TOP, CROP_BOTTOM = detect_content_bounds(first_frame)

cropped_first_frame = first_frame[CROP_TOP:CROP_BOTTOM, :]

CROP_HEIGHT, CROP_WIDTH = cropped_first_frame.shape[:2]

# ==================================================
# ASCII DIMENSIONS
# ==================================================

# Calculate rows from actual footage, not the
# original portrait video.

ROWS = max(
    1,
    int(
        (CROP_HEIGHT / CROP_WIDTH)
        * COLS
        * CELL_W
        / CELL_H
    )
)

VIDEO_WIDTH = COLS * CELL_W
VIDEO_HEIGHT = ROWS * CELL_H

print("--------------------------------")
print("GRAYSCALE ASCII PLAYER")
print("FPS:", fps)
print("TOTAL FRAMES:", total_frames)
print("DURATION:", round(duration, 2))
print("ORIGINAL SIZE:", first_frame.shape[1], "x", first_frame.shape[0])
print("CROP:", CROP_TOP, "to", CROP_BOTTOM)
print("CROPPED SIZE:", CROP_WIDTH, "x", CROP_HEIGHT)
print("ASCII COLUMNS:", COLS)
print("ASCII ROWS:", ROWS)
print("ZOOM X:", ZOOM_X)
print("ZOOM Y:", ZOOM_Y)
print("--------------------------------")

# ==================================================
# WINDOW SETUP
# ==================================================

display_info = pygame.display.Info()

monitor_width = display_info.current_w
monitor_height = display_info.current_h

available_width = max(640, monitor_width - 80)
available_height = max(400, monitor_height - 160)

window_width = min(
    VIDEO_WIDTH,
    available_width
)

video_window_height = min(
    VIDEO_HEIGHT,
    available_height - UI_HEIGHT
)

windowed_size = (
    window_width,
    video_window_height + UI_HEIGHT
)

screen = pygame.display.set_mode(
    windowed_size,
    pygame.RESIZABLE
)

pygame.display.set_caption(
    "Grayscale ASCII Eye Player"
)

clock = pygame.time.Clock()

# ==================================================
# PLAYBACK VARIABLES
# ==================================================

running = True
paused = False
fullscreen = False

video_position = 0.0
playback_start = time.perf_counter()

current_frame = first_frame
frame_number = 1

audio_process = None

# ==================================================
# AUDIO FUNCTIONS
# ==================================================

def stop_audio():

    global audio_process

    if audio_process is not None:

        if audio_process.poll() is None:

            audio_process.terminate()
            audio_process.wait()

        audio_process = None


def start_audio(position):

    global audio_process

    stop_audio()

    audio_process = subprocess.Popen(
        [
            "ffplay",
            "-nodisp",
            "-autoexit",
            "-loglevel", "error",
            "-ss", str(max(0, position)),
            AUDIO_PATH
        ],
        stdin=subprocess.DEVNULL,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        creationflags=subprocess.CREATE_NO_WINDOW
    )

# ==================================================
# TIME FORMATTING
# ==================================================

def format_time(seconds):

    seconds = max(0, int(seconds))

    minutes = seconds // 60
    remaining_seconds = seconds % 60

    return f"{minutes:02}:{remaining_seconds:02}"

# ==================================================
# VIDEO SEEKING
# ==================================================

def seek_video(position):

    global video_position
    global playback_start
    global frame_number
    global current_frame

    video_position = max(
        0,
        min(position, max(0, duration - 1 / fps))
    )

    target_frame = min(
        int(video_position * fps),
        max(0, total_frames - 1)
    )

    cap.set(
        cv2.CAP_PROP_POS_FRAMES,
        target_frame
    )

    ret, frame = cap.read()

    if ret:

        current_frame = frame
        frame_number = target_frame + 1

    playback_start = (
        time.perf_counter() - video_position
    )

    if not paused:
        start_audio(video_position)

# ==================================================
# GRAYSCALE ASCII CONVERSION
# ==================================================

def draw_ascii(frame):

    # Remove the same black bars from every frame
    cropped = frame[CROP_TOP:CROP_BOTTOM, :]

    # Optional independent zoom
    height, width = cropped.shape[:2]

    crop_width = max(
        1,
        min(width, int(width / ZOOM_X))
    )

    crop_height = max(
        1,
        min(height, int(height / ZOOM_Y))
    )

    center_x = width // 2
    center_y = height // 2

    x1 = max(0, center_x - crop_width // 2)
    y1 = max(0, center_y - crop_height // 2)

    cropped = cropped[
        y1:y1 + crop_height,
        x1:x1 + crop_width
    ]

    small = cv2.resize(
        cropped,
        (COLS, ROWS),
        interpolation=cv2.INTER_AREA
    )

    gray = cv2.cvtColor(
        small,
        cv2.COLOR_BGR2GRAY
    )

    output = pygame.Surface(
        (VIDEO_WIDTH, VIDEO_HEIGHT)
    )

    for y in range(ROWS):

        for x in range(COLS):

            brightness = int(gray[y, x])

            index = int(
                brightness / 255 * (len(ASCII_CHARS) - 1)
            )

            character = ASCII_CHARS[index]

            text = font.render(
                character,
                True,
                (brightness, brightness, brightness)
            )

            output.blit(
                text,
                (x * CELL_W, y * CELL_H)
            )

    return output

# ==================================================
# CONTROL PANEL
# ==================================================

def get_progress_bar_rect():

    panel_top = screen.get_height() - UI_HEIGHT

    return pygame.Rect(
        20,
        panel_top + 42,
        max(1, screen.get_width() - 40),
        10
    )


def draw_progress_bar():

    panel_top = screen.get_height() - UI_HEIGHT

    pygame.draw.rect(
        screen,
        (30, 30, 30),
        (0, panel_top, screen.get_width(), UI_HEIGHT)
    )

    time_text = (
        format_time(video_position)
        + " / "
        + format_time(duration)
    )

    screen.blit(
        ui_font.render(
            time_text,
            True,
            (255, 255, 255)
        ),
        (20, panel_top + 10)
    )

    status = "PAUSED" if paused else "PLAYING"

    status_color = (
        (255, 190, 50) if paused
        else (80, 220, 120)
    )

    status_surface = ui_font.render(
        status,
        True,
        status_color
    )

    screen.blit(
        status_surface,
        (
            screen.get_width() - status_surface.get_width() - 20,
            panel_top + 10
        )
    )

    bar = get_progress_bar_rect()

    pygame.draw.rect(
        screen,
        (85, 85, 85),
        bar,
        border_radius=5
    )

    progress = 0

    if duration > 0:

        progress = max(
            0,
            min(1, video_position / duration)
        )

    filled_width = int(bar.width * progress)

    if filled_width > 0:

        pygame.draw.rect(
            screen,
            (0, 180, 255),
            (
                bar.x,
                bar.y,
                filled_width,
                bar.height
            ),
            border_radius=5
        )

    pygame.draw.circle(
        screen,
        (255, 255, 255),
        (bar.x + filled_width, bar.centery),
        6
    )

    controls = (
        "SPACE: Pause/Play   "
        "LEFT/RIGHT: Seek 5s   "
        "F: Fullscreen   "
        "ESC: Exit"
    )

    controls_surface = small_font.render(
        controls,
        True,
        (220, 220, 220)
    )

    controls_x = max(
        10,
        (screen.get_width() - controls_surface.get_width()) // 2
    )

    screen.blit(
        controls_surface,
        (controls_x, panel_top + 68)
    )

# ==================================================
# MOUSE SEEKING
# ==================================================

def handle_progress_click(mouse_position):

    bar = get_progress_bar_rect()

    if bar.inflate(0, 20).collidepoint(mouse_position):

        if duration <= 0:
            return

        percentage = (
            (mouse_position[0] - bar.x) / bar.width
        )

        percentage = max(0, min(1, percentage))

        seek_video(percentage * duration)

# ==================================================
# AUDIO VALIDATION
# ==================================================

if not os.path.exists(AUDIO_PATH):
    raise FileNotFoundError(
        "Audio file not found: " + AUDIO_PATH
    )

start_audio(0)

# ==================================================
# MAIN PLAYBACK LOOP
# ==================================================

print("GRAYSCALE PLAYBACK STARTED")

while running:

    for event in pygame.event.get():

        if event.type == pygame.QUIT:

            running = False

        elif event.type == pygame.VIDEORESIZE:

            if not fullscreen:

                screen = pygame.display.set_mode(
                    event.size,
                    pygame.RESIZABLE
                )

        elif event.type == pygame.KEYDOWN:

            if event.key == pygame.K_ESCAPE:

                running = False

            elif event.key == pygame.K_SPACE:

                paused = not paused

                if paused:

                    video_position = min(
                        time.perf_counter() - playback_start,
                        duration
                    )

                    stop_audio()

                else:

                    playback_start = (
                        time.perf_counter() - video_position
                    )

                    start_audio(video_position)

            elif event.key == pygame.K_f:

                fullscreen = not fullscreen

                if fullscreen:

                    screen = pygame.display.set_mode(
                        (0, 0),
                        pygame.FULLSCREEN
                    )

                else:

                    screen = pygame.display.set_mode(
                        windowed_size,
                        pygame.RESIZABLE
                    )

            elif event.key == pygame.K_LEFT:

                seek_video(
                    video_position - SEEK_SECONDS
                )

            elif event.key == pygame.K_RIGHT:

                seek_video(
                    video_position + SEEK_SECONDS
                )

        elif event.type == pygame.MOUSEBUTTONDOWN:

            if event.button == 1:
                handle_progress_click(event.pos)

    if not running:
        break

    # VIDEO TIMING
    if not paused:

        video_position = (
            time.perf_counter() - playback_start
        )

        if duration > 0 and video_position >= duration:

            running = False
            break

        target_frame = int(video_position * fps)

        while frame_number <= target_frame:

            ret, next_frame = cap.read()

            if not ret:

                running = False
                break

            current_frame = next_frame
            frame_number += 1

        if not running:
            break

    # DISPLAY VIDEO
    screen.fill((0, 0, 0))

    ascii_surface = draw_ascii(current_frame)

    video_area_width = screen.get_width()

    video_area_height = max(
        1,
        screen.get_height() - UI_HEIGHT
    )

    scale_x = video_area_width / VIDEO_WIDTH
    scale_y = video_area_height / VIDEO_HEIGHT

    scale = min(scale_x, scale_y)

    display_width = max(
        1,
        int(VIDEO_WIDTH * scale)
    )

    display_height = max(
        1,
        int(VIDEO_HEIGHT * scale)
    )

    display_surface = pygame.transform.scale(
        ascii_surface,
        (display_width, display_height)
    )

    video_x = (video_area_width - display_width) // 2
    video_y = (video_area_height - display_height) // 2

    screen.blit(
        display_surface,
        (video_x, video_y)
    )

    draw_progress_bar()

    pygame.display.flip()

    clock.tick(60)

# ==================================================
# CLEANUP
# ==================================================

stop_audio()
cap.release()
pygame.quit()

print("Grayscale ASCII playback finished.")
