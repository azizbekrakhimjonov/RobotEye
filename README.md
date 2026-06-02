# RoboEyes Library
---

## Installation
1. Install required dependencies:
  ```bash
   pip install -r requirements.txt
   ```

   ```bash
   pip install pygame
   ```
2. Run:
   ```bash
   python main.py
   ```

---
### General

- **`begin(screen_width, screen_height, max_framerate)`**: Initialize RoboEyes.
- **`update()`**: Update eye animations with frame rate limiting.
- **`drawEyes()`**: Draw eyes without frame rate limiting.

### Configurations

- **`setWidth(left, right)`**: Set width of eyes.
- **`setHeight(left, right)`**: Set height of eyes.
- **`setBorderradius(left, right)`**: Set border radius.
- **`setSpacebetween(space)`**: Adjust spacing between eyes.
- **`setCyclops(on_off)`**: Toggle single-eye mode.

### Expressions and Animations

- **`setMood(mood)`**: Set mood (`HAPPY`, `TIRED`, `ANGRY`, `DEFAULT`).
- **`anim_confused()`**: Confused animation.
- **`anim_laugh()`**: Laughing animation.
- **`blink(left=1, right=1)`**: Blink one or both eyes.

### Macro Animators

- **`setAutoblinker(on_off, interval, variation)`**: Random blinking.
- **`setIdleMode(on_off, interval, variation)`**: Random repositioning.
