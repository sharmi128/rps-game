import cv2
import mediapipe as mp
import random
import time

mp_hands = mp.solutions.hands
mp_draw = mp.solutions.drawing_utils

# Initialize MediaPipe Hands
hands = mp_hands.Hands(max_num_hands=1, min_detection_confidence=0.7)

# Finger tip IDs
TIP_IDS = [4, 8, 12, 16, 20]

# Function to detect fingers
def fingers_up(hand_landmarks):
    fingers = []

    # Thumb
    if hand_landmarks.landmark[TIP_IDS[0]].x < hand_landmarks.landmark[TIP_IDS[0]-1].x:
        fingers.append(1)
    else:
        fingers.append(0)

    # Fingers
    for id in range(1,5):
        if hand_landmarks.landmark[TIP_IDS[id]].y < hand_landmarks.landmark[TIP_IDS[id]-2].y:
            fingers.append(1)
        else:
            fingers.append(0)
    return fingers

# Map fingers to gesture
def detect_gesture(fingers):
    if fingers == [0,0,0,0,0]:
        return "Rock"
    elif fingers == [1,1,1,1,1]:
        return "Paper"
    elif fingers[1]==1 and fingers[2]==1 and fingers[0]==0 and fingers[3]==0 and fingers[4]==0:
        return "Scissors"
    else:
        return "Unknown"

# Start camera
cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)

if not cap.isOpened():
    print("Cannot open camera")
    exit()

# Game loop
computer_choice = random.choice(["Rock","Paper","Scissors"])
round_time = 5  # 5 seconds per round
start_time = time.time()

while True:
    ret, frame = cap.read()
    if not ret:
        break

    frame = cv2.flip(frame,1)
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = hands.process(rgb)

    player_choice = "No hand"

    if results.multi_hand_landmarks:
        for handLms in results.multi_hand_landmarks:
            mp_draw.draw_landmarks(frame, handLms, mp_hands.HAND_CONNECTIONS)
            fingers = fingers_up(handLms)
            player_choice = detect_gesture(fingers)

    # Display computer choice and player choice
    cv2.putText(frame, f"Computer: {computer_choice}", (10,50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0,0,255), 2)
    cv2.putText(frame, f"You: {player_choice}", (10,100), cv2.FONT_HERSHEY_SIMPLEX, 1, (0,255,0), 2)

    # Countdown timer
    timer = round_time - int(time.time() - start_time)
    cv2.putText(frame, f"Time: {timer}", (10,150), cv2.FONT_HERSHEY_SIMPLEX, 1, (255,0,0), 2)

    # Check round end
    if timer <= 0:
        # Decide winner
        if player_choice == computer_choice:
            result = "Draw"
        elif (player_choice=="Rock" and computer_choice=="Scissors") or \
             (player_choice=="Paper" and computer_choice=="Rock") or \
             (player_choice=="Scissors" and computer_choice=="Paper"):
            result = "You Win!"
        else:
            result = "Computer Wins!"

        cv2.putText(frame, f"Result: {result}", (10,200), cv2.FONT_HERSHEY_SIMPLEX, 1, (0,255,255), 2)
        cv2.imshow("Rock Paper Scissors", frame)
        cv2.waitKey(3000)  # Show result for 3 sec

        # Reset round
        computer_choice = random.choice(["Rock","Paper","Scissors"])
        start_time = time.time()
        continue

    cv2.imshow("Rock Paper Scissors", frame)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
