#include <Servo.h>
#include <SoftwareSerial.h>

#define Trig 12
#define Echo 13

#define ENA 5
#define ENB 6

#define IN1 3
#define IN2 4
#define IN3 2
#define IN4 7

#define LEFT_SENSOR A0
#define RIGHT_SENSOR A1
#define SOIL_SENSOR A2
#define BUZZER A3

#define BT_RX 11
#define BT_TX 8

Servo cameraServo;
Servo armServo;

SoftwareSerial BT(BT_RX, BT_TX);

float cm;

void setup()
{
  Serial.begin(9600);
  BT.begin(9600);

  pinMode(Trig, OUTPUT);
  pinMode(Echo, INPUT);

  pinMode(IN1, OUTPUT);
  pinMode(IN2, OUTPUT);
  pinMode(IN3, OUTPUT);
  pinMode(IN4, OUTPUT);

  pinMode(ENA, OUTPUT);
  pinMode(ENB, OUTPUT);

  pinMode(BUZZER, OUTPUT);

  cameraServo.attach(9);
  armServo.attach(10);

  cameraServo.write(90);
  armServo.write(90);
}

void loop()
{
  readUltrasonic();

  int leftFF = digitalRead(LEFT_SENSOR);
  int rightFF = digitalRead(RIGHT_SENSOR);

  int soil = analogRead(SOIL_SENSOR);

  Serial.print("Distance:");
  Serial.print(cm);

  Serial.print(" Soil:");
  Serial.print(soil);

  Serial.print(" Left:");
  Serial.print(leftFF);

  Serial.print(" Right:");
  Serial.println(rightFF);

  // Send to Raspberry Pi
  Serial.print("DATA:");
  Serial.print(cm);
  Serial.print(",");
  Serial.print(soil);
  Serial.print(",");
  Serial.print(leftFF);
  Serial.print(",");
  Serial.println(rightFF);

  if (soil < 350)
  {
    tone(BUZZER, 1000, 200);
  }

  if (cm < 20)
  {
    STOP();
    back();
    delay(500);
    Right();
    delay(400);
  }
  else
  {
    forward();
  }

  if (BT.available())
  {
    char cmd = BT.read();

    switch(cmd)
    {
      case 'F':
        forward();
      break;

      case 'B':
        back();
      break;

      case 'L':
        Left();
      break;

      case 'R':
        Right();
      break;

      case 'S':
        STOP();
      break;

      case 'U':
        cameraServo.write(0);
      break;

      case 'V':
        cameraServo.write(180);
      break;

      case 'A':
        armServo.write(0);
      break;

      case 'Z':
        armServo.write(180);
      break;
    }
  }

  delay(100);
}

void readUltrasonic()
{
  digitalWrite(Trig, LOW);
  delayMicroseconds(2);

  digitalWrite(Trig, HIGH);
  delayMicroseconds(10);

  digitalWrite(Trig, LOW);

  float temp = pulseIn(Echo, HIGH);

  cm = (temp * 17) / 1000;
}

void forward()
{
  analogWrite(ENA, 220);
  analogWrite(ENB, 220);

  digitalWrite(IN1, HIGH);
  digitalWrite(IN2, LOW);

  digitalWrite(IN3, LOW);
  digitalWrite(IN4, HIGH);
}

void back()
{
  analogWrite(ENA, 220);
  analogWrite(ENB, 220);

  digitalWrite(IN1, LOW);
  digitalWrite(IN2, HIGH);

  digitalWrite(IN3, HIGH);
  digitalWrite(IN4, LOW);
}

void Left()
{
  analogWrite(ENA, 220);
  analogWrite(ENB, 220);

  digitalWrite(IN1, LOW);
  digitalWrite(IN2, HIGH);

  digitalWrite(IN3, LOW);
  digitalWrite(IN4, HIGH);
}

void Right()
{
  analogWrite(ENA, 220);
  analogWrite(ENB, 220);

  digitalWrite(IN1, HIGH);
  digitalWrite(IN2, LOW);

  digitalWrite(IN3, HIGH);
  digitalWrite(IN4, LOW);
}

void STOP()
{
  digitalWrite(ENA, LOW);
  digitalWrite(ENB, LOW);

  digitalWrite(IN1, LOW);
  digitalWrite(IN2, LOW);

  digitalWrite(IN3, LOW);
  digitalWrite(IN4, LOW);
}