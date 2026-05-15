# 🚀 AI-Based Gesture & Voice Controlled Rescue Robot

## 📌 Project Overview
This project is an AI-powered rescue robot system that combines voice commands, hand gesture recognition, and intelligent obstacle detection. The robot navigates a simulated environment, avoids obstacles using AI logic, and completes rescue missions safely based on user instructions.

---

## 🎯 Features
- 🎤 Voice-controlled robot movement (forward, backward, left, right, stop)
- ✋ Gesture-based control using hand movements
- 🤖 AI obstacle detection and automatic path adjustment
- 🧠 Smart navigation to avoid collisions
- 👨‍🚒 Rescue mission simulation (human rescue & delivery system)
- 🎮 Game-like interactive environment using Pygame

---

## 🛠️ Technologies Used
- Python
- Pygame
- OpenCV
- MediaPipe
- SpeechRecognition
- Threading
- Random

---

## 📁 Project Structure
```
ai-controlled-gesture-voice-rescue-robot/
│
├── images/
│   ├── robot.png
│   ├── human.png
│   ├── obstacle.png
│   ├── safezone.png
│   └── map.png
│
├── videos/
|    ├── Demo1_gesture.mp4
│    └── Demo1_voice.mp4
|
├── sounds/
│   ├── button-click.mp3
│   ├── loading-sweep.mp3
│   └── gamebg_music.mp3
│
├── main1.py
├── gesture_game.py
├── speech_game.py
├── gesture_instructions.py
├── voice_instructions.py
└── README.md
```

---

## ⚙️ How to Run

### 1. Install dependencies

pip install pygame opencv-python mediapipe SpeechRecognition pyaudio


### 2. Run the project

python main1.py


---

## 🧠 Working Concept
- User gives input using voice or gestures
- Robot receives command and moves accordingly
- AI checks for obstacles in path
- If obstacle found, AI selects safe direction automatically
- Robot continues mission without stopping
- Robot rescues humans and delivers them to safe zone

---

## 🎮 Game Flow
1. Start Menu
2. Select Voice or Gesture Mode
3. Instructions Screen
4. Gameplay
5. Rescue mission completion popup

---

## 🎥 Demo Video

[Watch Demo Video](https://github.com/shailu992/ai-controlled-gesture-voice-rescue-robot/blob/main/videos/Demo1_gesture.mp4)

[Watch Demo Video](https://raw.githubusercontent.com/shailu992/ai-controlled-gesture-voice-rescue-robot/main/videos/Demo1_voice.mp4)

---

## 🚀 Future Improvements
- Real-time robot hardware integration
- Advanced AI path planning (A* algorithm)
- Deep learning-based gesture recognition
- Mobile app control system
