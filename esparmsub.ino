#include <ESP32Servo.h>

Servo servoShoulder;
Servo servoElbow;
Servo servoWrist;

int pinShoulder = 2;  // D2
int pinElbow = 4;     // D4
int pinWrist = 5;     // D5

int currentSA = 90, currentEA = 90, currentWA = 90;
String inputString = "";
bool stringComplete = false;

void setup() {
  Serial.begin(115200);
  servoShoulder.attach(pinShoulder);
  servoElbow.attach(pinElbow);
  servoWrist.attach(pinWrist);
  
  servoShoulder.write(currentSA);
  servoElbow.write(currentEA);
  servoWrist.write(currentWA);

  Serial.println(" 3-Servo Ready (Shoulder, Elbow, Wrist)");
}

void loop() {
  if (stringComplete) {
    stringComplete = false;

    int comma1 = inputString.indexOf(',');
    int comma2 = inputString.indexOf(',', comma1 + 1);

    if (comma1 > 0 && comma2 > 0) {
      int targetSA = inputString.substring(0, comma1).toInt();
      int targetEA = inputString.substring(comma1 + 1, comma2).toInt();
      int targetWA = inputString.substring(comma2 + 1).toInt();

      targetSA = constrain(targetSA, 0, 180);
      targetEA = constrain(targetEA, 0, 180);
      targetWA = constrain(targetWA, 0, 180);

      smoothMove(currentSA, targetSA, servoShoulder, "Shoulder");
      smoothMove(currentEA, targetEA, servoElbow, "Elbow");
      smoothMove(currentWA, targetWA, servoWrist, "Wrist");
    }

    inputString = "";
  }
}

void smoothMove(int &currentAngle, int targetAngle, Servo &servo, String name) {
  int diff = targetAngle - currentAngle;
  if (diff > 60) diff = 60;
  if (diff < -60) diff = -60;

  int steps = abs(diff) / 15;  // 15° per step
  int stepDir = (diff > 0) ? -15 : 15;

  for (int i = 0; i < steps; i++) {
    currentAngle += stepDir;
    servo.write(currentAngle);
    Serial.print(name); Serial.print(" → "); Serial.println(currentAngle);
    delay(250);  //  250ms delay per 15° move
  }

  if (currentAngle != targetAngle) {
    currentAngle = targetAngle;
    servo.write(currentAngle);
    Serial.print(name); Serial.print(" Final: "); Serial.println(currentAngle);
  }
}

void serialEvent() {
  while (Serial.available()) {
    char inChar = (char)Serial.read();
    if (inChar == '\n') stringComplete = true;
    else inputString += inChar;
  }
}

