#include <SoftwareSerial.h>
#include <Servo.h>

// Motor driver pins
const int motorLeftForward = 2;
const int motorLeftBackward = 3;
const int motorRightForward = 4;
const int motorRightBackward = 5;

// Ultrasonic sensor pins
const int trigPin = 7;
const int echoPin = 6;

// Analog sensors
const int soilPin = A0;
const int leftSensorPin = A1;
const int rightSensorPin = A2;

// Servo pins
const int servoBasePin = 9;
const int servoArmPin = 10;

// Buzzer pin
const int buzzerPin = A3;

// Communication pins
const int btRxPin = 11;
const int btTxPin = 8;
const int simRxPin = 12;
const int simTxPin = 13;

SoftwareSerial btSerial(btRxPin, btTxPin);
SoftwareSerial simSerial(simRxPin, simTxPin);
Servo baseServo;
Servo armServo;

unsigned long lastTelemetry = 0;
unsigned long telemetryInterval = 1000;
int moistureThreshold = 400;

void setup() {
  pinMode(motorLeftForward, OUTPUT);
  pinMode(motorLeftBackward, OUTPUT);
  pinMode(motorRightForward, OUTPUT);
  pinMode(motorRightBackward, OUTPUT);

  pinMode(trigPin, OUTPUT);
  pinMode(echoPin, INPUT);
  pinMode(buzzerPin, OUTPUT);

  pinMode(soilPin, INPUT);
  pinMode(leftSensorPin, INPUT);
  pinMode(rightSensorPin, INPUT);

  baseServo.attach(servoBasePin);
  armServo.attach(servoArmPin);
  baseServo.write(90);
  armServo.write(90);

  Serial.begin(115200);
  btSerial.begin(9600);
  simSerial.begin(9600);

  sendSMS("+1234567890", "Rover initialized and ready.");
}

void loop() {
  if (Serial.available()) {
    String command = Serial.readStringUntil('\n');
    processCommand(command);
  }
  if (btSerial.available()) {
    String command = btSerial.readStringUntil('\n');
    processCommand(command);
  }

  unsigned long now = millis();
  if (now - lastTelemetry > telemetryInterval) {
    sendTelemetry();
    lastTelemetry = now;
  }
}

void processCommand(String command) {
  command.trim();
  if (command.length() == 0) {
    return;
  }

  if (command.startsWith("move:")) {
    String direction = command.substring(5);
    runMovement(direction);
  } else if (command.startsWith("sms:")) {
    int firstColon = command.indexOf(':', 4);
    if (firstColon > 0) {
      String number = command.substring(4, firstColon);
      String message = command.substring(firstColon + 1);
      sendSMS(number, message);
    }
  } else if (command.startsWith("servo:")) {
    String action = command.substring(6);
    if (action == "scan") {
      baseServo.write(30);
      delay(500);
      baseServo.write(150);
      delay(500);
      baseServo.write(90);
    }
  }
}

void runMovement(String direction) {
  digitalWrite(motorLeftForward, LOW);
  digitalWrite(motorLeftBackward, LOW);
  digitalWrite(motorRightForward, LOW);
  digitalWrite(motorRightBackward, LOW);

  if (direction == "forward") {
    digitalWrite(motorLeftForward, HIGH);
    digitalWrite(motorRightForward, HIGH);
  } else if (direction == "backward") {
    digitalWrite(motorLeftBackward, HIGH);
    digitalWrite(motorRightBackward, HIGH);
  } else if (direction == "left") {
    digitalWrite(motorLeftBackward, HIGH);
    digitalWrite(motorRightForward, HIGH);
  } else if (direction == "right") {
    digitalWrite(motorLeftForward, HIGH);
    digitalWrite(motorRightBackward, HIGH);
  } else {
    stopMotors();
  }
}

void stopMotors() {
  digitalWrite(motorLeftForward, LOW);
  digitalWrite(motorLeftBackward, LOW);
  digitalWrite(motorRightForward, LOW);
  digitalWrite(motorRightBackward, LOW);
}

float readDistance() {
  digitalWrite(trigPin, LOW);
  delayMicroseconds(2);
  digitalWrite(trigPin, HIGH);
  delayMicroseconds(10);
  digitalWrite(trigPin, LOW);

  long duration = pulseIn(echoPin, HIGH, 25000);
  float distance = duration * 0.034 / 2.0;
  if (distance <= 0 || distance > 300) {
    return 999.0;
  }
  return distance;
}

int readSoil() {
  return analogRead(soilPin);
}

int readLeftSensor() {
  return analogRead(leftSensorPin);
}

int readRightSensor() {
  return analogRead(rightSensorPin);
}

String getObstacleStatus(float distance) {
  return distance < 25.0 ? "blocked" : "clear";
}

void sendTelemetry() {
  float distance = readDistance();
  int soilValue = readSoil();
  int leftValue = readLeftSensor();
  int rightValue = readRightSensor();
  String obstacle = getObstacleStatus(distance);

  String payload = "distance:" + String(distance, 1) + ",soil:" + String(soilValue) + ",left:" + String(leftValue) + ",right:" + String(rightValue) + ",obstacle:" + obstacle;
  Serial.println(payload);

  if (soilValue < moistureThreshold) {
    tone(buzzerPin, 1000, 200);
    sendSMS("+1234567890", "Warning: Soil moisture low in field section.");
  }
}

void sendSMS(String number, String message) {
  simSerial.println("AT");
  delay(1000);
  simSerial.println("AT+CMGF=1");
  delay(1000);
  simSerial.print("AT+CMGS=\"");
  simSerial.print(number);
  simSerial.println("\"");
  delay(1000);
  simSerial.print(message);
  simSerial.write(26);
  delay(5000);
}
