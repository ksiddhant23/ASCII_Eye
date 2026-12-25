# ASCII Eye Player

A Python-based video player that transforms video footage into animated
ASCII art, with audio playback, adjustable zoom, fullscreen support, and
interactive playback controls.

The project includes two visual experiences:

-   **Grayscale ASCII Eye Player** -- Displays the video using grayscale
    ASCII characters.
-   **Colour ASCII Eye Player** -- Displays the video using coloured
    ASCII characters, preserving the original colours of the footage.

Both players use the same source video and audio.

------------------------------------------------------------------------

## 1. Features

-   Real-time video-to-ASCII conversion.
-   Grayscale and colour playback modes.
-   Original audio playback.
-   Automatic detection and removal of black bars.
-   Improved video scaling and display sizing.
-   Configurable horizontal and vertical zoom.
-   Resizable application window.
-   Fullscreen playback.
-   Interactive progress bar.
-   Pause and resume functionality.
-   Five-second forward and backward seeking.
-   Dedicated playback control panel.
-   Video diagnostics displayed in the terminal.

## 2. Project Structure

``` text
Eye ASCII/
├── eye.py              # Grayscale ASCII player
├── colour_eye.py       # Colour ASCII player
├── eye.mp4             # Original video file
├── eye.wav             # Extracted audio file
└── README.md           # Project documentation
```

  File              Description
  ----------------- -----------------------------------------
  `eye.py`          Main grayscale ASCII video player
  `colour_eye.py`   Colour ASCII video player
  `eye.mp4`         Original video source
  `eye.wav`         Audio extracted from the original video
  `README.md`       Project documentation

## 3. Technologies Used

  Technology        Purpose
  ----------------- --------------------------------------------------------
  Python            Main programming language
  OpenCV            Video reading, frame processing and image manipulation
  Pygame CE         Window management, rendering and playback controls
  FFmpeg / FFplay   Audio extraction and playback
  NumPy             Image-processing support used by OpenCV

## 4. Prerequisites

Install:

1.  Python 3.x
2.  Visual Studio Code (recommended)
3.  FFmpeg
4.  OpenCV
5.  Pygame CE

### Install Python packages

Open the VS Code terminal and run:

``` powershell
python -m pip install opencv-python pygame-ce
```

### Install FFmpeg

On Windows, install FFmpeg using:

``` powershell
winget install -e --id Gyan.FFmpeg
```

Verify the installation:

``` powershell
ffmpeg -version
ffplay -version
```

Both commands should return version information.

## 5. Audio Extraction

The original video is stored as `eye.mp4`. Its audio is extracted
separately into `eye.wav` using FFmpeg.

Run this command from the project directory:

``` powershell
ffmpeg -i eye.mp4 -vn -acodec pcm_s16le -ar 44100 -ac 2 eye.wav
```

Explanation:

-   `-i eye.mp4` -- Input video.
-   `-vn` -- Excludes video.
-   `-acodec pcm_s16le` -- Uses PCM audio encoding.
-   `-ar 44100` -- Sets the audio sampling rate to 44.1 kHz.
-   `-ac 2` -- Produces stereo audio.
-   `eye.wav` -- Output audio file.

The player uses FFplay to play the extracted audio independently of the
Pygame video window.

## 6. Running the Application

Open the project folder in Visual Studio Code and open its integrated
terminal.

### Grayscale ASCII Player

``` powershell
python eye.py
```

### Colour ASCII Player

``` powershell
python colour_eye.py
```

The applications run independently. Close one player before launching
the other if you do not want both running simultaneously.

## 7. Playback Controls

  Control                       Function
  ----------------------------- ----------------------------------------
  `SPACE`                       Pause or resume playback
  `LEFT ARROW`                  Rewind by 5 seconds
  `RIGHT ARROW`                 Forward by 5 seconds
  `F`                           Toggle fullscreen mode
  `ESC`                         Exit the application
  Mouse click on progress bar   Jump to the selected playback position

The playback panel displays the current playback time, total video
duration, playback status, progress bar and keyboard shortcuts.

## 8. Configuration

Both players include configurable parameters near the beginning of their
Python files.

### ASCII resolution

``` python
COLS = 180
```

Controls the horizontal number of ASCII characters. Increasing the value
can improve detail but requires more processing.

### ASCII character set

``` python
ASCII_CHARS = " .:-=+*#%@"
```

Characters are selected according to pixel brightness. The character set
can be changed to experiment with different visual styles.

### Zoom configuration

``` python
ZOOM_X = 1.0
ZOOM_Y = 1.0
```

These parameters control horizontal and vertical zoom independently.

  Configuration   Effect
  --------------- --------------------------
  `1.0, 1.0`      Original cropped footage
  `1.2, 1.0`      Horizontal zoom
  `1.0, 1.2`      Vertical zoom
  `1.5, 1.5`      Zoom in both directions

Higher values crop more of the outer image, so use them carefully.

### Playback configuration

``` python
SEEK_SECONDS = 5
UI_HEIGHT = 100
```

-   `SEEK_SECONDS` controls the number of seconds skipped when seeking.
-   `UI_HEIGHT` controls the height of the playback control panel.

### Black-bar detection

``` python
BLACK_THRESHOLD = 5
CROP_PADDING = 5
```

These parameters control automatic black-bar detection.

-   `BLACK_THRESHOLD` determines the brightness threshold used to
    identify image content.
-   `CROP_PADDING` preserves a small margin around the detected footage.

The crop boundaries are detected using the first video frame and reused
during playback to prevent unwanted vertical movement.

## 9. How the Application Works

### Stage 1 -- Video initialization

OpenCV loads the source video and retrieves its frame rate, total number
of frames, duration and frame dimensions.

### Stage 2 -- Black-bar detection

The first frame is analysed to identify rows containing actual image
content. Unnecessary black areas above and below the footage are
removed.

### Stage 3 -- ASCII dimension calculation

The cropped video dimensions are used to calculate the appropriate
number of ASCII rows. This maintains the aspect ratio of the actual
footage.

### Stage 4 -- Frame processing

Each video frame is resized to the configured ASCII dimensions.

-   In the grayscale player, pixel brightness determines the ASCII
    character and its grayscale intensity.
-   In the colour player, pixel brightness determines the ASCII
    character while the original pixel colour determines its display
    colour.

### Stage 5 -- Rendering

Pygame renders the ASCII characters onto the application window. The
rendered image is scaled to fit the available video area while retaining
its proportions.

### Stage 6 -- Audio playback

FFplay independently plays the extracted WAV audio. The application
restarts audio at the appropriate position when playback resumes or the
user seeks.

### Stage 7 -- Playback controls

Pygame handles keyboard and mouse events for playback, seeking,
fullscreen mode and application exit.

## 10. Troubleshooting

### Video file cannot be opened

Verify that `eye.mp4` exists in the project directory and that
`VIDEO_PATH` points to the correct location.

### Audio is not playing

Verify that:

-   `eye.wav` exists.
-   FFmpeg and FFplay are installed.
-   `ffplay -version` works in the terminal.
-   Windows allows FFplay to access the audio device.

### ASCII image appears too small

Check the following configuration:

``` python
COLS = 180
ZOOM_X = 1.0
ZOOM_Y = 1.0
```

Also check the crop dimensions printed in the terminal.

### Black bars remain visible

Review:

``` python
BLACK_THRESHOLD = 5
CROP_PADDING = 5
```

The threshold may need adjustment depending on the brightness of the
source footage.

### Playback is slow

Try reducing the ASCII resolution:

``` python
COLS = 140
```

A lower character count reduces the amount of rendering work required
for every frame.

## 11. Future Enhancements

Potential improvements for future versions include:

-   Better frame-accurate audio/video synchronization.
-   Adjustable playback speed.
-   Additional ASCII character styles.
-   User-selectable colour themes.
-   Brightness and contrast adjustment.
-   Adjustable ASCII resolution through the interface.
-   Volume controls.
-   Screenshot capture.
-   Support for additional video formats.
-   Automatic selection between grayscale and colour modes.

## 12. Project Information

  -----------------------------------------------------------------------
  Property                            Value
  ----------------------------------- -----------------------------------
  Project                             ASCII Eye Player

  Language                            Python

  Platform                            Windows

  Application type                    Desktop video player

  Main purpose                        Convert video footage into animated
                                      ASCII art while retaining audio and
                                      interactive playback controls
  -----------------------------------------------------------------------

------------------------------------------------------------------------

*Built with Python, OpenCV, Pygame CE and FFmpeg.*
