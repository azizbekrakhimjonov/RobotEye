import pygame
import sys
import random
import cv2
import threading
from ultralytics import YOLO

# Constants for colors
BGCOLOR = (0, 0, 0)           # Black background
MAINCOLOR = (255, 255, 255)   # White drawings

# Mood Types
DEFAULT = 0
TIRED = 1
ANGRY = 2
HAPPY = 3

# Predefined Positions
N = 1   # Top center
NE = 2  # Top right
E = 3   # Middle right
SE = 4  # Bottom right
S = 5   # Bottom center
SW = 6  # Bottom left
W = 7   # Middle left
NW = 8  # Top left
CENTER = 0

class RoboEyes:
    def __init__(self, draw_surface, width=320, height=240, frame_rate=50):
        self.surface = draw_surface
        self.screen_width = width
        self.screen_height = height
        self.frame_interval = 1000 / frame_rate  
        self.fps_timer = pygame.time.get_ticks()

        # Mood and expressions
        self.tired = False
        self.angry = False
        self.happy = False
        self.curious = False
        self.cyclops = False
        self.eyeL_open = False
        self.eyeR_open = False

        # Eye Geometry
        self.space_between_default = 10  
        self.space_between_current = self.space_between_default
        self.space_between_next = self.space_between_default

        # Left Eye
        self.eyeLwidth_default = 100   
        self.eyeLheight_default = 100
        self.eyeLwidth_current = self.eyeLwidth_default
        self.eyeLheight_current = 1  
        self.eyeLwidth_next = self.eyeLwidth_default
        self.eyeLheight_next = self.eyeLheight_default
        self.eyeLheight_offset = 0
        self.eyeLborder_radius_default = 20  
        self.eyeLborder_radius_current = self.eyeLborder_radius_default
        self.eyeLborder_radius_next = self.eyeLborder_radius_default

        # Right Eye
        self.eyeRwidth_default = self.eyeLwidth_default
        self.eyeRheight_default = self.eyeLheight_default
        self.eyeRwidth_current = self.eyeRwidth_default
        self.eyeRheight_current = 1  
        self.eyeRwidth_next = self.eyeRwidth_default
        self.eyeRheight_next = self.eyeRheight_default
        self.eyeRheight_offset = 0
        self.eyeRborder_radius_default = 20
        self.eyeRborder_radius_current = self.eyeRborder_radius_default
        self.eyeRborder_radius_next = self.eyeRborder_radius_default

        # Coordinates
        self.eyeLx_default = (self.screen_width - (self.eyeLwidth_default + self.space_between_default + self.eyeRwidth_default)) // 2
        self.eyeLy_default = (self.screen_height - self.eyeLheight_default) // 2
        self.eyeLx = self.eyeLx_default
        self.eyeLy = self.eyeLy_default
        self.eyeLx_next = self.eyeLx
        self.eyeLy_next = self.eyeLy

        self.eyeRx_default = self.eyeLx + self.eyeLwidth_current + self.space_between_default
        self.eyeRy_default = self.eyeLy
        self.eyeRx = self.eyeRx_default
        self.eyeRy = self.eyeRy_default
        self.eyeRx_next = self.eyeRx
        self.eyeRy_next = self.eyeRy

        # Eyelids
        self.eyelids_height_max = self.eyeLheight_default // 2
        self.eyelids_tired_height = 0
        self.eyelids_tired_height_next = self.eyelids_tired_height
        self.eyelids_angry_height = 0
        self.eyelids_angry_height_next = self.eyelids_angry_height
        self.eyelids_happy_bottom_offset_max = (self.eyeLheight_default // 2) + 6  
        self.eyelids_happy_bottom_offset = 0
        self.eyelids_happy_bottom_offset_next = 0

        # Flicker and Timers
        self.hFlicker = False
        self.hFlicker_alternate = False
        self.hFlicker_amplitude = 4  
        self.vFlicker = False
        self.vFlicker_alternate = False
        self.vFlicker_amplitude = 20  

        self.autoblinker = False
        self.blink_interval = 2000  
        self.blink_interval_variation = 4000  
        self.blink_timer = pygame.time.get_ticks()

        self.idle = False
        self.idle_interval = 5000  
        self.idle_interval_variation = 5000  
        self.idle_animation_timer = pygame.time.get_ticks()

        self.confused = False
        self.confused_animation_timer = 0
        self.confused_animation_duration = 500  
        self.confused_toggle = True

        self.laugh = False
        self.laugh_animation_timer = 0
        self.laugh_animation_duration = 500  
        self.laugh_toggle = True

    def begin(self):
        self.clear_display()
        self.eyeLheight_current = 1
        self.eyeRheight_current = 1

    def update(self):
        current_time = pygame.time.get_ticks()
        if current_time - self.fps_timer >= self.frame_interval:
            self.drawEyes()
            self.fps_timer = current_time

    def setMood(self, mood):
        if mood == TIRED:
            self.tired = True; self.angry = False; self.happy = False
        elif mood == ANGRY:
            self.tired = False; self.angry = True; self.happy = False
        elif mood == HAPPY:
            self.tired = False; self.angry = False; self.happy = True
        else:
            self.tired = False; self.angry = False; self.happy = False

    def setPosition(self, position):
        if position == N:
            self.eyeLx_next = self.getScreenConstraint_X() // 2
            self.eyeLy_next = 0
        elif position == NE:
            self.eyeLx_next = self.getScreenConstraint_X()
            self.eyeLy_next = 0
        elif position == E:
            self.eyeLx_next = self.getScreenConstraint_X()
            self.eyeLy_next = self.getScreenConstraint_Y() // 2
        elif position == SE:
            self.eyeLx_next = self.getScreenConstraint_X()
            self.eyeLy_next = self.getScreenConstraint_Y()
        elif position == S:
            self.eyeLx_next = self.getScreenConstraint_X() // 2
            self.eyeLy_next = self.getScreenConstraint_Y()
        elif position == SW:
            self.eyeLx_next = 0
            self.eyeLy_next = self.getScreenConstraint_Y()
        elif position == W:
            self.eyeLx_next = 0
            self.eyeLy_next = self.getScreenConstraint_Y() // 2
        elif position == NW:
            self.eyeLx_next = 0
            self.eyeLy_next = 0
        else:
            self.eyeLx_next = self.getScreenConstraint_X() // 2
            self.eyeLy_next = self.getScreenConstraint_Y() // 2

    # Sun'iy koordinata berish (YOLO uchun)
    def setDirectPosition(self, target_x, target_y):
        """Kameradan kelgan 0.0 - 1.0 koordinatalar bo'yicha ko'zni yo'naltirish"""
        constraint_x = self.getScreenConstraint_X()
        constraint_y = self.getScreenConstraint_Y()
        self.eyeLx_next = int(target_x * constraint_x)
        self.eyeLy_next = int(target_y * constraint_y)

    def setAutoblinker(self, active, interval=2, variation=4):
        self.autoblinker = active
        self.blink_interval = interval * 1000
        self.blink_interval_variation = variation * 1000

    def setIdleMode(self, active, interval=5, variation=5):
        self.idle = active
        self.idle_interval = interval * 1000
        self.idle_interval_variation = variation * 1000

    def setCuriosity(self, curious_bit): self.curious = curious_bit
    def setCyclops(self, cyclops_bit): self.cyclops = cyclops_bit
    def setHFlicker(self, flicker_bit, amplitude=4): self.hFlicker = flicker_bit; self.hFlicker_amplitude = amplitude
    def setVFlicker(self, flicker_bit, amplitude=20): self.vFlicker = flicker_bit; self.vFlicker_amplitude = amplitude
    def getScreenConstraint_X(self): return self.screen_width - self.eyeLwidth_current - self.space_between_current - self.eyeRwidth_current
    def getScreenConstraint_Y(self): return self.screen_height - self.eyeLheight_default
    
    def close(self, left=True, right=True):
        if left: self.eyeLheight_next = 1; self.eyeL_open = False
        if right: self.eyeRheight_next = 1; self.eyeR_open = False
    def open_eyes(self, left=True, right=True):
        if left: self.eyeL_open = True
        if right: self.eyeR_open = True
    def blink(self, left=True, right=True):
        self.close(left, right); self.open_eyes(left, right)
    def anim_confused(self): self.confused = True
    def anim_laugh(self): self.laugh = True

    def drawEyes(self):
        current_time = pygame.time.get_ticks()

        if self.curious:
            if self.eyeLx_next <= 20: self.eyeLheight_offset = 16
            elif self.eyeLx_next >= (self.getScreenConstraint_X() - 20) and self.cyclops: self.eyeLheight_offset = 16
            else: self.eyeLheight_offset = 0
            if self.eyeRx_next >= self.screen_width - self.eyeRwidth_current - 20: self.eyeRheight_offset = 16
            else: self.eyeRheight_offset = 0
        else:
            self.eyeLheight_offset = 0; self.eyeRheight_offset = 0

        self.eyeLheight_current = (self.eyeLheight_current + self.eyeLheight_next + self.eyeLheight_offset) // 2
        self.eyeLy += ((self.eyeLheight_default - self.eyeLheight_current) // 2) - self.eyeLheight_offset // 2

        self.eyeRheight_current = (self.eyeRheight_current + self.eyeRheight_next + self.eyeRheight_offset) // 2
        self.eyeRy += ((self.eyeRheight_default - self.eyeRheight_current) // 2) - self.eyeRheight_offset // 2

        if self.eyeL_open and self.eyeLheight_current <= 1 + self.eyeLheight_offset: self.eyeLheight_next = self.eyeLheight_default
        if self.eyeR_open and self.eyeRheight_current <= 1 + self.eyeRheight_offset: self.eyeRheight_next = self.eyeRheight_default

        self.eyeLwidth_current = (self.eyeLwidth_current + self.eyeLwidth_next) // 2
        self.eyeRwidth_current = (self.eyeRwidth_current + self.eyeRwidth_next) // 2
        self.space_between_current = (self.space_between_current + self.space_between_next) // 2

        self.eyeLx = (self.eyeLx + self.eyeLx_next) // 2
        self.eyeLy = (self.eyeLy + self.eyeLy_next) // 2

        self.eyeRx_next = self.eyeLx_next + self.eyeLwidth_current + self.space_between_current
        self.eyeRy_next = self.eyeLy_next
        self.eyeRx = (self.eyeRx + self.eyeRx_next) // 2
        self.eyeRy = (self.eyeRy + self.eyeRy_next) // 2

        self.eyeLborder_radius_current = (self.eyeLborder_radius_current + self.eyeLborder_radius_next) // 2
        self.eyeRborder_radius_current = (self.eyeRborder_radius_current + self.eyeRborder_radius_next) // 2

        if self.autoblinker and (current_time >= self.blink_timer):
            self.blink()
            self.blink_timer = current_time + self.blink_interval + random.randint(0, self.blink_interval_variation)

        if self.laugh:
            if self.laugh_toggle: self.setVFlicker(True, 10); self.laugh_animation_timer = current_time; self.laugh_toggle = False
            elif current_time >= self.laugh_animation_timer + self.laugh_animation_duration: self.setVFlicker(False, 0); self.laugh_toggle = True; self.laugh = False

        if self.confused:
            if self.confused_toggle: self.setHFlicker(True, 40); self.confused_animation_timer = current_time; self.confused_toggle = False
            elif current_time >= self.confused_animation_timer + self.confused_animation_duration: self.setHFlicker(False, 0); self.confused_toggle = True; self.confused = False

        if self.idle and (current_time >= self.idle_animation_timer):
            self.eyeLx_next = random.randint(0, self.getScreenConstraint_X())
            self.eyeLy_next = random.randint(0, self.getScreenConstraint_Y())
            self.idle_animation_timer = current_time + self.idle_interval + random.randint(0, self.idle_interval_variation)

        if self.hFlicker:
            offset = self.hFlicker_amplitude if self.hFlicker_alternate else -self.hFlicker_amplitude
            self.eyeLx += offset; self.eyeRx += offset
            self.hFlicker_alternate = not self.hFlicker_alternate

        if self.vFlicker:
            offset = self.vFlicker_amplitude if self.vFlicker_alternate else -self.vFlicker_amplitude
            self.eyeLy += offset; self.eyeRy += offset
            self.vFlicker_alternate = not self.vFlicker_alternate

        if self.cyclops:
            self.eyeRwidth_current = 0; self.eyeRheight_current = 0; self.space_between_current = 0

        self.clear_display()

        # Draw Eyes Base
        self.draw_eye(self.eyeLx, self.eyeLy, self.eyeLwidth_current, self.eyeLheight_current, self.eyeLborder_radius_current, MAINCOLOR)
        if not self.cyclops:
            self.draw_eye(self.eyeRx, self.eyeRy, self.eyeRwidth_current, self.eyeRheight_current, self.eyeRborder_radius_current, MAINCOLOR)

        # Mood Transitions
        self.eyelids_tired_height_next = self.eyeLheight_current // 2 if self.tired else 0
        self.eyelids_angry_height_next = self.eyeLheight_current // 2 if self.angry else 0
        self.eyelids_happy_bottom_offset_next = self.eyeLheight_current // 2 if self.happy else 0

        # Tired Eyelids Draw
        self.eyelids_tired_height = (self.eyelids_tired_height + self.eyelids_tired_height_next) // 2
        if self.eyelids_tired_height > 0:
            if not self.cyclops:
                pygame.draw.polygon(self.surface, BGCOLOR, [(self.eyeLx, self.eyeLy - 1), (self.eyeLx + self.eyeLwidth_current, self.eyeLy - 1), (self.eyeLx, self.eyeLy + self.eyelids_tired_height - 1)])
                pygame.draw.polygon(self.surface, BGCOLOR, [(self.eyeRx, self.eyeRy - 1), (self.eyeRx + self.eyeRwidth_current, self.eyeRy - 1), (self.eyeRx + self.eyeRwidth_current, self.eyeRy + self.eyelids_tired_height - 1)])

        # Angry Eyelids Draw
        self.eyelids_angry_height = (self.eyelids_angry_height + self.eyelids_angry_height_next) // 2
        if self.eyelids_angry_height > 0:
            if not self.cyclops:
                pygame.draw.polygon(self.surface, BGCOLOR, [(self.eyeLx, self.eyeLy - 1), (self.eyeLx + self.eyeLwidth_current, self.eyeLy - 1), (self.eyeLx + self.eyeLwidth_current, self.eyeLy + self.eyelids_angry_height - 1)])
                pygame.draw.polygon(self.surface, BGCOLOR, [(self.eyeRx, self.eyeRy - 1), (self.eyeRx + self.eyeRwidth_current, self.eyeRy - 1), (self.eyeRx, self.eyeRy + self.eyelids_angry_height - 1)])

        # Happy Eyelids Draw
        self.eyelids_happy_bottom_offset = (self.eyelids_happy_bottom_offset + self.eyelids_happy_bottom_offset_next) // 2
        if self.eyelids_happy_bottom_offset > 0:
            pygame.draw.rect(self.surface, BGCOLOR, (self.eyeLx - 2, (self.eyeLy + self.eyeLheight_current) - self.eyelids_happy_bottom_offset + 2, self.eyeLwidth_current + 4, self.eyeLheight_default))
            if not self.cyclops:
                pygame.draw.rect(self.surface, BGCOLOR, (self.eyeRx - 2, (self.eyeRy + self.eyeRheight_current) - self.eyelids_happy_bottom_offset + 2, self.eyeRwidth_current + 4, self.eyeRheight_default))

    def draw_eye(self, x, y, width, height, border_radius, color):
        eye_rect = pygame.Rect(x, y, width, height)
        if border_radius > 0: pygame.draw.rect(self.surface, color, eye_rect, border_radius=border_radius)
        else: pygame.draw.rect(self.surface, color, eye_rect)

    def clear_display(self): self.surface.fill(BGCOLOR)


# GLOBAL VARIABLES FOR THREAD SHARE
shared_data = {
    'target_x': 0.5,
    'target_y': 0.5,
    'mood': DEFAULT,
    'trigger_laugh': False,
    'person_detected': False
}

def yolo_camera_thread():
    """YOLO modelini alohida thread ichida ishlatish (FPS tushib ketmasligi uchun)"""
    # Pose model odam tana a'zolarini (skeletini) aniqlaydi
    model = YOLO("yolov8n-pose.pt")
    cap = cv2.VideoCapture(0)
    
    # Kameraning o'lchamlarini olish
    cam_width = cap.get(cv2.CAP_PROP_FRAME_WIDTH) or 640
    cam_height = cap.get(cv2.CAP_PROP_FRAME_HEIGHT) or 480

    while cap.isOpened():
        success, frame = cap.read()
        if not success:
            continue

        # Tasvirni oyna sifatida gorizontal o'giramiz (Ko'z teskari qaramasligi uchun)
        frame = cv2.flip(frame, 1)

        # YOLO orqali aniqlash
        results = model(frame, verbose=False, stream=True)
        
        detected = False
        for r in results:
            if r.boxes and len(r.boxes) > 0:
                detected = True
                # Eng birinchi aniqlangan odamni olamiz
                box = r.boxes[0]
                keypoints = r.keypoints[0] if r.keypoints else None

                # 1. Odam markazi koordinatasi (X, Y) ni 0.0 - 1.0 oralig'iga o'tkazamiz
                x1, y1, x2, y2 = box.xyxy[0].tolist()
                center_x = ((x1 + x2) / 2) / cam_width
                center_y = ((y1 + y2) / 2) / cam_height

                shared_data['target_x'] = center_x
                shared_data['target_y'] = center_y

                # 2. O'tirish yoki Qo'l ko'tarishni skelet nuqtalaridan aniqlash
                if keypoints is not None and keypoints.xy is not None and len(keypoints.xy[0]) > 0:
                    xy = keypoints.xy[0].tolist() # COCO Keypoints list
                    
                    # Kerakli nuqtalar IDlari: 
                    # 0: Burun, 5: Chap elka, 6: O'ng elka, 9: Chap bilak, 10: O'ng bilak
                    try:
                        nose_y = xy[0][1]
                        left_shoulder_y = xy[5][1]
                        right_shoulder_y = xy[6][1]
                        left_wrist_y = xy[9][1]
                        right_wrist_y = xy[10][1]

                        # Qo'l ko'tarilganini tekshirish (Bilak burundan yoki elka chizig'idan yuqoridaligi)
                        # Tasvir koordinatalarida Y-o'qi tepadan pastga qarab o'sadi, shuning uchun Y kichik bo'lsa tepada bo'ladi.
                        if (left_wrist_y < nose_y and left_wrist_y > 0) or (right_wrist_y < nose_y and right_wrist_y > 0):
                            shared_data['mood'] = HAPPY
                            shared_data['trigger_laugh'] = True
                        
                        # O'tirgan holatni tekshirish (Masalan, elka chizig'i kamera balandligining yarmidan pastda bo'lsa)
                        elif left_shoulder_y > (cam_height * 0.55):
                            shared_data['mood'] = TIRED
                        
                        # Oddiy tik turgan holat
                        else:
                            shared_data['mood'] = DEFAULT
                    except IndexError:
                        pass
                break
        
        shared_data['person_detected'] = detected

        # OpenCV oynasida ko'rishni xohlasangiz quyidagi 2 qatorni ochib qo'ying:
        # cv2.imshow("YOLO Tracker Feed", frame)
        # if cv2.waitKey(1) & 0xFF == ord('q'): break

    cap.release()
    cv2.destroyAllWindows()


def main():
    pygame.init()

    # Screen settings (Sizning koddagi 90 gradus burilgan ekran nastroykasi)
    screen_width = 240   
    screen_height = 320  
    window = pygame.display.set_mode((screen_width, screen_height))
    pygame.display.set_caption("YOLO Interaktiv RoboEyes")

    # Unrotated Surface
    draw_width = 320
    draw_height = 240
    draw_surface = pygame.Surface((draw_width, draw_height))
    draw_surface.fill(BGCOLOR)

    # Create RoboEyes instance
    robo_eyes = RoboEyes(draw_surface, width=draw_width, height=draw_height, frame_rate=50)
    robo_eyes.begin()

    # Avtomatik rejimlar
    robo_eyes.setAutoblinker(True, interval=3, variation=2)
    robo_eyes.setCuriosity(True)

    # YOLOni alohida oqimda (Thread) ishga tushirish
    yolo_thread = threading.Thread(target=yolo_camera_thread, daemon=True)
    yolo_thread.start()

    clock = pygame.time.Clock()

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

        # YOLO ma'lumotlarini Pygame ga qo'llash
        if shared_data['person_detected']:
            # 1. Ko'zni odam turgan tomonga qaratish
            robo_eyes.setDirectPosition(shared_data['target_x'], shared_data['target_y'])
            
            # 2. Emotsiyani yangilash
            robo_eyes.setMood(shared_data['mood'])
            
            # 3. Qo'l ko'targanda kulish animatsiyasini bir marta chaqirish
            if shared_data['trigger_laugh']:
                robo_eyes.anim_laugh()
                shared_data['trigger_laugh'] = False # reset trigger
            
            # Agar odam ko'rinsa, qidiruv (idle) rejimini o'chiramiz
            robo_eyes.setIdleMode(False)
        else:
            # Agar ekranda hech kim bo'lmasa, ko'zlar odatiy rejimga qaytadi va atrofni qidiradi (Idle)
            robo_eyes.setMood(DEFAULT)
            robo_eyes.setIdleMode(True, interval=4, variation=3)

        # Update RoboEyes
        robo_eyes.update()

        # Rotate surface by -90 degrees (Sizning koddagi kabi)
        rotated_surface = pygame.transform.rotate(draw_surface, -90)
        rotated_rect = rotated_surface.get_rect(center=window.get_rect().center)

        window.fill(BGCOLOR)
        window.blit(rotated_surface, rotated_rect)
        pygame.display.flip()

        clock.tick(60)

if __name__ == "__main__":
    main()