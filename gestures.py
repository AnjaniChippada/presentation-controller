# Hand Gesture Controlled System


import cv2
import mediapipe as mp
import pyautogui
import time

# Step 1: Initialize MediaPipe Hands
mp_hands = mp.solutions.hands
hands = mp_hands.Hands()
mp_draw = mp.solutions.drawing_utils

# Step 2: Initialize Video Capture
cap = cv2.VideoCapture(0)

# Step 3: Cooldown Timer to prevent multiple triggers
last_action_time = 0
cooldown = 1.5   # seconds between actions

while cap.isOpened():
    ret, frame = cap.read()
    if not ret:
        break

    # Flip for selfie-view
    frame = cv2.flip(frame, 1)
    frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = hands.process(frame_rgb)

    gesture = None
    current_time = time.time()

    if results.multi_hand_landmarks:
        for hand_landmarks in results.multi_hand_landmarks:
            mp_draw.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)

            # Collect landmark positions
            landmark_list = []
            h, w, c = frame.shape
            for id, lm in enumerate(hand_landmarks.landmark):
                cx, cy = int(lm.x * w), int(lm.y * h)
                landmark_list.append([cx, cy])

            # Gesture recognition logic
            if len(landmark_list) != 0 and (current_time - last_action_time) > cooldown:
                
                # 👍 Thumbs Up → Play/Pause
                if (landmark_list[4][1] < landmark_list[3][1] and 
                    all(landmark_list[f][1] > landmark_list[f-2][1] for f in [8,12,16,20])):
                    gesture = "Thumbs Up → Play/Pause"
                    pyautogui.press("space")
                    last_action_time = current_time

                # ✊ Fist → Stop Presentation
                elif all(landmark_list[f][1] > landmark_list[f-2][1] for f in [8,12,16,20]):
                    gesture = "Fist → Stop"
                    pyautogui.press("esc")
                    last_action_time = current_time

                # 👉 Point Right → Next Slide / Next Track
                elif (landmark_list[8][0] > landmark_list[6][0] and 
                      all(landmark_list[f][1] > landmark_list[f-2][1] for f in [12,16,20])):
                    gesture = "Point Right → Next"
                    pyautogui.press("right")
                    last_action_time = current_time

                # 👈 Point Left → Previous Slide / Track
                elif (landmark_list[8][0] < landmark_list[6][0] and 
                      all(landmark_list[f][1] > landmark_list[f-2][1] for f in [12,16,20])):
                    gesture = "Point Left → Previous"
                    pyautogui.press("left")
                    last_action_time = current_time

            # Show gesture text
            if gesture:
                cv2.putText(frame, gesture, (landmark_list[0][0] - 50, landmark_list[0][1] - 50),
                            cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 3, cv2.LINE_AA)

    # Step 4: Show Video
    cv2.imshow("Gesture Controller", frame)

    # Exit on 'q'
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

# Step 5: Release Resources
cap.release()
cv2.destroyAllWindows()
