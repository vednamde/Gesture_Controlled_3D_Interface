import cv2
from hand_tracker import HandTracker
from gesture_engine import GestureEngine
from renderer import Renderer
from controller import Controller
from sound_manager import SoundManager

def main():
    cap = cv2.VideoCapture(0)
    detector = HandTracker()
    engine = GestureEngine()
    renderer = Renderer(width=1400, height=900)
    controller = Controller()
    sound_manager = SoundManager()
    
    sound_manager.play('startup')

    while True:
        success, img = cap.read()
        if not success:
            print("Failed to read from camera")
            break
        
        img = cv2.flip(img, 1) # Mirror image for natural interaction
            
        img = detector.findHands(img)
        
        # Get landmarks for up to 2 hands
        lmList1, label1 = detector.findPosition(img, handNo=0)
        lmList2, label2 = detector.findPosition(img, handNo=1)
        
        gestures_right = {}
        gestures_left = {}
        
        # Assign to Right/Left based on label if available, else assume 0 is Right
        if label1 == "Right":
            gestures_right = engine.process_gestures(lmList1)
        elif label1 == "Left":
            gestures_left = engine.process_gestures(lmList1)
        elif lmList1: # Fallback if no label or unknown
             gestures_right = engine.process_gestures(lmList1)

        if label2 == "Right":
            gestures_right = engine.process_gestures(lmList2)
        elif label2 == "Left":
            gestures_left = engine.process_gestures(lmList2)
            
        controller.update(gestures_right, gestures_left, sound_manager)
        
        # Display info on screen
        if gestures_right:
            cv2.putText(img, f"Scale: {gestures_right['scale']}", (10, 50), cv2.FONT_HERSHEY_PLAIN, 2, (255, 0, 0), 2)
            cv2.putText(img, f"Rot: {gestures_right['rotation']}", (10, 80), cv2.FONT_HERSHEY_PLAIN, 2, (255, 0, 0), 2)
            if gestures_right['swipe']:
                cv2.putText(img, f"SWIPE: {gestures_right['swipe']}", (200, 200), cv2.FONT_HERSHEY_PLAIN, 5, (0, 255, 255), 5)

        # cv2.imshow("Gesture Controlled 3D Interface", img) # REMOVED
        
        # Render 3D Scene + Camera Feed
        state = controller.get_state()
        actions = renderer.render(state, img)
        
        if actions is None: # Quit signal
            break
            
        for action in actions:
            if action == 'record':
                controller.toggle_recording()
            elif action == 'replay':
                controller.start_replay()
        
        # Keyboard Input (Pygame handles 'h', 'q' now, but we kept 'r', 'p' in main loop via cv2.waitKey before)
        # Wait, cv2.waitKey is gone if we remove imshow window? 
        # Actually cv2.waitKey works with HighGUI windows. If we have no window, it might not work.
        # We should move ALL input handling to Pygame in renderer.py or handle it here via Pygame events.
        # Let's move 'r' and 'p' to renderer.py or handle pygame events here.
        # Since renderer.render() consumes events, we should probably handle them there or return them.
        # For now, let's assume renderer handles 'q' and 'h'. 
        # We need to handle 'r' and 'p' for controller.
        # Let's modify renderer.render to return keys or handle them.
        # Or better: main.py shouldn't rely on cv2.waitKey anymore.
        
        # Let's just rely on renderer returning False to break.
        # We need to move 'r' and 'p' handling to renderer or pass controller to renderer?
        # Or renderer returns list of pressed keys?
        # Let's keep it simple: We'll add 'r' and 'p' handling inside renderer.render() and return commands?
        # Or just pass controller to render()? No, separation of concerns.
        # Let's just check pygame events in main loop? 
        # But renderer.render() calls pygame.event.get(). This clears the queue.
        # So we MUST handle all events in renderer.render().
        
        # For this step, I will just comment out cv2 stuff. 
        # I will need to fix input handling in next step if I missed it.
        # User said "Remove cv2.imshow... And the ESC key handling."
        # So I will remove cv2.waitKey block.
    
    cap.release()
    cv2.destroyAllWindows()
    
    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()
