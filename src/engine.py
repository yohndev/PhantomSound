import cv2
import numpy as np

try:
    import mediapipe.python.solutions.hands as mp_hands
except ImportError:
    import mediapipe.solutions.hands as mp_hands


class PhantomEngine:
    def __init__(self, controller):
        self.sound = controller
        self.sound_needs_release = True
        self.hands = mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=1,
            min_detection_confidence=0.7,
            min_tracking_confidence=0.5,
        )
    def process_sound_gesture(self, hand, frame_w, frame_h):
        def distance(first, second):
            return np.hypot(
                (first.x - second.x) * frame_w,
                (first.y - second.y) * frame_h,
            )

        pinch_distance = distance(hand[4], hand[8])
        palm_size = distance(hand[0], hand[9])
        if palm_size < 1:
            self.sound.stop_adjustment()
            self.sound_needs_release = True
            return

        pinch_ratio = pinch_distance / palm_size
        if self.sound_needs_release:
            if pinch_ratio > 0.45:
                self.sound_needs_release = False
            return

        if self.sound.is_adjusting:
            if pinch_ratio > 0.45:
                self.sound.stop_adjustment()
            else:
                self.sound.update_adjustments(hand[8].y)
        elif pinch_ratio < 0.30:
            self.sound.start_adjustment(hand[8].y)

    def run(self):
        cap = cv2.VideoCapture(0)
        try:
            while cap.isOpened():
                success, image = cap.read()
                if not success:
                    self.sound.stop_adjustment()
                    self.sound_needs_release = True
                    break

                image = cv2.flip(image, 1)
                frame_h, frame_w = image.shape[:2]
                rgb_image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
                results = self.hands.process(rgb_image)
                if results.multi_hand_landmarks:
                    hand = results.multi_hand_landmarks[0].landmark
                    self.process_sound_gesture(hand, frame_w, frame_h)
                    color = (0, 255, 0) if self.sound.is_adjusting else (150, 0, 0)
                    for landmark_id in (4, 8):
                        point = hand[landmark_id]
                        position = (int(point.x * frame_w), int(point.y * frame_h))
                        cv2.circle(image, position, 4, color, cv2.FILLED)
                else:
                    self.sound.stop_adjustment()
                    self.sound_needs_release = True

                cv2.imshow("PhantomSound - Vision Debug", image)
                if cv2.waitKey(5) & 0xFF == 27:
                    break
        finally:
            self.sound.stop_adjustment()
            self.sound_needs_release = True
            cap.release()
            self.hands.close()
            cv2.destroyAllWindows()
