# 🎮 Gesture Controlled 3D Interface

> A futuristic, gesture-controlled 3D interface inspired by Iron Man's holographic technology. Control 3D objects with your hands in real-time using computer vision and OpenGL.

![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)
![OpenCV](https://img.shields.io/badge/OpenCV-4.x-green.svg)
![MediaPipe](https://img.shields.io/badge/MediaPipe-Latest-orange.svg)
![PyOpenGL](https://img.shields.io/badge/PyOpenGL-3.x-red.svg)

## ✨ Features

### 🤚 Advanced Hand Tracking
- **Real-time hand detection** using Google's MediaPipe with optimized performance
- **Dual-hand support** with automatic left/right hand recognition
- **Smooth landmark tracking** with EMA (Exponential Moving Average) filtering
- **Neon-style visual feedback** with glowing fingertip indicators

### 🎯 Gesture Recognition
- **Pinch Gesture**: Scale and zoom 3D objects (normalized 0.5x - 3.0x range)
- **Wrist Rotation**: Rotate objects using natural hand orientation
- **Hand Movement**: Move objects in 3D space by moving your hand
- **Swipe Detection**: Velocity-based swipe detection to switch between models
- **Grab Detection**: Curl-based finger detection for grabbing actions
- **Pointing Detection**: Precise index finger pointing recognition

### 🎨 3D Rendering & UI
- **Unified OpenGL window** with integrated camera feed and 3D rendering
- **Holographic UI elements**: Floating circular menus and radial status graphs
- **Air drawing mode**: Draw 3D lines in space with your index finger
- **Smooth transformations** with configurable smoothing factors
- **Real-time performance** optimized for 60 FPS

### 🎵 Interactive Feedback
- **Synthesized sound effects** for all interactions
- **Startup tone**: Rising frequency sweep (200Hz - 800Hz)
- **Swipe sound**: Filtered noise with Gaussian envelope
- **Select/Grab**: High-frequency ping (1200Hz)
- **Mode switch**: Tech chirp (2000Hz)

### 📹 Recording & Playback
- **Record gesture sessions** for later playback
- **Replay recordings** to demonstrate interactions
- **Session management** with start/stop controls

## 🚀 Installation

### Prerequisites
- Python 3.8 or higher
- Webcam
- OpenGL-compatible graphics card

### Setup

1. **Clone the repository:**
   ```bash
   git clone <repository_url>
   cd "Gesture Controlled"
   ```

2. **Create a virtual environment (recommended):**
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```
   
   Or install manually:
   ```bash
   pip install opencv-python mediapipe numpy pygame PyOpenGL PyOpenGL_accelerate
   ```

### Dependencies
- `opencv-python` (4.x+): Camera capture and image processing
- `mediapipe`: Hand tracking and landmark detection
- `numpy`: Numerical computations and array operations
- `pygame`: Window management and audio synthesis
- `PyOpenGL`: 3D rendering engine
- `PyOpenGL_accelerate`: Performance optimization for OpenGL

## 📖 Usage

### Starting the Application

```bash
python main.py
```

The application will:
1. Initialize the webcam
2. Open a unified OpenGL window (1400x900)
3. Start hand tracking
4. Play a startup sound
5. Begin rendering the 3D interface

### Basic Workflow

1. **Position your hands** in front of the camera
2. **Use your right hand** to manipulate the 3D object
3. **Use your left hand** for mode controls and menu interactions
4. **Watch the UI** for real-time feedback on gestures and modes

## 🎮 Controls

### Hand Gestures

| Gesture | Hand | Action | Description |
|---------|------|--------|-------------|
| **Pinch** (Thumb + Index) | Right | Scale Object | Bring thumb and index finger together/apart to zoom |
| **Wrist Rotation** | Right | Rotate Object | Rotate your wrist to rotate the object |
| **Hand Movement** | Right | Move Object | Move your hand to reposition the object |
| **Swipe Left/Right** | Right | Switch Model | Quick horizontal swipe to change 3D models |
| **Pointing** (Index Extended) | Right | Draw in Air | Point with index finger in drawing mode |
| **Pinch** | Left | Toggle Drawing Mode | Enable/disable air drawing |
| **Grab** (Fist) | Left | Clear Canvas | Close all fingers to clear drawings |

### Keyboard Controls

| Key | Action | Description |
|-----|--------|-------------|
| **R** | Record | Start/stop recording gesture session |
| **P** | Playback | Replay recorded gesture session |
| **H** | Help | Toggle help overlay |
| **Q** | Quit | Exit application |

## 🏗️ Project Architecture

```
Gesture Controlled/
├── main.py                 # Application entry point and main loop
├── hand_tracker.py         # MediaPipe hand detection wrapper
├── gesture_engine.py       # Gesture recognition and processing
├── controller.py           # Application state management
├── renderer.py             # OpenGL rendering engine
├── sound_manager.py        # Audio synthesis and playback
├── assets/                 # Asset files
│   ├── models/            # 3D model files
│   ├── shaders/           # GLSL shader files
│   └── sounds/            # Audio files
└── ui/                    # UI components
```

### Module Descriptions

#### `main.py`
- **Purpose**: Application orchestration
- **Responsibilities**:
  - Camera initialization and frame capture
  - Module coordination (tracker, engine, renderer, controller)
  - Main event loop
  - Frame mirroring for natural interaction

#### `hand_tracker.py`
- **Purpose**: Hand detection and tracking
- **Key Features**:
  - MediaPipe Hands integration
  - Landmark smoothing with EMA filter (α=0.35)
  - Left/Right hand classification
  - Configurable detection confidence (0.6)
  - Model complexity optimization (level 0 for speed)

#### `gesture_engine.py`
- **Purpose**: Gesture recognition
- **Algorithms**:
  - **Scale**: Thumb-index distance normalization (18-160px → 0.5-3.0x)
  - **Rotation**: Wrist-to-index angle calculation with adaptive smoothing
  - **Grab**: Curl detection for 4 fingers (threshold: 3/4 curled)
  - **Pointing**: Index extended + other fingers curled
  - **Swipe**: Velocity-based detection with cooldown (8px/frame threshold)

#### `controller.py`
- **Purpose**: State management
- **Features**:
  - Smooth parameter interpolation (configurable α values)
  - Recording/playback system
  - Drawing mode management
  - UI message handling
  - Position normalization (-1 to +1 range)

#### `renderer.py`
- **Purpose**: 3D rendering and visualization
- **Capabilities**:
  - Unified window with camera feed texture
  - 3D object rendering with transformations
  - Holographic UI elements
  - Air drawing visualization
  - Text rendering
  - Event handling

#### `sound_manager.py`
- **Purpose**: Audio feedback
- **Implementation**:
  - NumPy-based waveform synthesis
  - Pygame mixer integration
  - Multiple sound types (startup, swipe, select, switch)
  - 44.1kHz stereo output

## 🔧 Technical Details

### Performance Optimizations

1. **Hand Tracking**:
   - Model complexity: 0 (fastest)
   - Static image mode: False (video mode)
   - Max hands: 2
   - Detection confidence: 0.6

2. **Smoothing**:
   - Landmark smoothing: α=0.35
   - Scale smoothing: α=0.18
   - Rotation smoothing: α=0.17 (with adaptive behavior)
   - Position smoothing: α=0.20

3. **Rendering**:
   - OpenGL line smoothing enabled
   - Blending enabled for transparency
   - Optimized texture updates for camera feed
   - Target: 60 FPS

### Gesture Detection Parameters

```python
# Pinch normalization
PINCH_MIN = 18px
PINCH_MAX = 160px

# Swipe detection
SWIPE_VELOCITY_THRESHOLD = 8px/frame
SWIPE_COOLDOWN = 10 frames
HISTORY_SIZE = 7 frames

# Smoothing factors
LANDMARK_ALPHA = 0.35
SCALE_ALPHA = 0.18
ROTATE_ALPHA = 0.17
POSITION_ALPHA = 0.20
```

## 🐛 Troubleshooting

### Camera Issues
- **Problem**: Camera not detected
- **Solution**: Check camera permissions and ensure no other application is using the camera

### Performance Issues
- **Problem**: Low FPS or lag
- **Solutions**:
  - Reduce window size in `main.py` (default: 1400x900)
  - Increase smoothing factors for more stability
  - Ensure good lighting conditions
  - Close other resource-intensive applications

### Hand Detection Issues
- **Problem**: Hands not detected
- **Solutions**:
  - Ensure adequate lighting
  - Keep hands within camera frame
  - Avoid complex backgrounds
  - Adjust `detectionCon` parameter in `HandTracker`

### Gesture Recognition Issues
- **Problem**: Gestures not recognized accurately
- **Solutions**:
  - Calibrate thresholds in `gesture_engine.py`
  - Adjust smoothing parameters
  - Ensure clear hand poses
  - Check for proper hand orientation

## 🎯 Future Enhancements

- [ ] Multi-model support with dynamic loading
- [ ] Custom gesture training
- [ ] VR headset integration
- [ ] Gesture macros and shortcuts
- [ ] Export/import recording sessions
- [ ] Multi-language support
- [ ] Advanced 3D object manipulation (stretch, deform)
- [ ] Collaborative multi-user mode
- [ ] Mobile device support

## 🤝 Contributing

Contributions are welcome! Please feel free to submit pull requests or open issues for bugs and feature requests.

## 📄 License

This project is open source and available under the MIT License.

## 🙏 Credits

- **Built by**: Ved Namde
- **Inspired by**: Tony Stark's holographic interface from Iron Man
- **Technologies**: MediaPipe (Google), OpenCV, PyOpenGL, Pygame

## 📞 Contact

For questions or feedback, please open an issue on GitHub.

---

**Note**: This is a prototype demonstration of gesture-controlled interfaces. Performance may vary based on hardware capabilities and environmental conditions.
