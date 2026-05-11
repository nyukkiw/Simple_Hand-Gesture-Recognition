import cv2
import mediapipe as mp
import math
from ctypes import cast, POINTER
from comtypes import CLSCTX_ALL
from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume
from pycaw.utils import AudioUtilities
from pycaw.api.endpointvolume import IAudioEndpointVolume

devices = AudioUtilities.GetSpeakers()

interface = devices.EndpointVolume

volume = interface

vol_range = volume.GetVolumeRange()

min_vol = vol_range[0]
max_vol = vol_range[1]

# ================= HAND =================

mp_hands = mp.solutions.hands
mp_draw = mp.solutions.drawing_utils

hands = mp_hands.Hands()

cam = cv2.VideoCapture(0)

while True:

    success, frame = cam.read()

    frame = cv2.flip(frame, 1)

    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

    results = hands.process(rgb)

    if results.multi_hand_landmarks:

        for hand_landmarks in results.multi_hand_landmarks:

            mp_draw.draw_landmarks(
                frame,
                hand_landmarks,
                mp_hands.HAND_CONNECTIONS
            )

            landmarks = hand_landmarks.landmark

            h, w, c = frame.shape

            # ibu jari
            x1 = int(landmarks[4].x * w)
            y1 = int(landmarks[4].y * h)

            # telunjuk
            x2 = int(landmarks[8].x * w)
            y2 = int(landmarks[8].y * h)

            # gambar titik
            cv2.circle(frame, (x1, y1), 10, (255,0,255), -1)
            cv2.circle(frame, (x2, y2), 10, (255,0,255), -1)

            # garis
            cv2.line(frame, (x1,y1), (x2,y2), (255,0,255), 3)

            # hitung jarak
            length = math.hypot(x2 - x1, y2 - y1)

            # convert jarak -> volume
            vol = min_vol + (length / 200) * (max_vol - min_vol)

            if vol < min_vol:
                vol = min_vol

            if vol > max_vol:
                vol = max_vol

            volume.SetMasterVolumeLevel(vol, None)

            cv2.putText(
                frame,
                f'Volume: {int(length)}',
                (10,70),
                cv2.FONT_HERSHEY_SIMPLEX,
                1,
                (0,255,0),
                3
            )

    cv2.imshow("Volume Control", frame)

    if cv2.waitKey(1) & 0xFF == 27:
        break

cam.release()
cv2.destroyAllWindows()