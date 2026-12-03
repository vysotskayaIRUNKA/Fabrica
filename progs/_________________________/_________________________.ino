#include <AccelStepper.h>

// Определяем интерфейс драйвера: 1 означает режим "Step / Direction"
#define DRIVER_INTERFACE_TYPE 1

// Пины для оси X на CNC Shield v3
#define X_STEP_PIN 2
#define X_DIR_PIN  5
#define X_ENABLE_PIN 8

// Создаем объект шагового двигателя
AccelStepper stepper(DRIVER_INTERFACE_TYPE, X_STEP_PIN, X_DIR_PIN);

void setup() {
  // Настраиваем пин Enable (на CNC Shield логика инвертированная: LOW = драйвер активен)
  pinMode(X_ENABLE_PIN, OUTPUT);
  digitalWrite(X_ENABLE_PIN, LOW); 

  // Устанавливаем максимальную скорость (шагов в секунду)
  stepper.setMaxSpeed(1000.0);
  
  // Устанавливаем ускорение (шагов в секунду за секунду)
  stepper.setAcceleration(500.0);
  
  // Устанавливаем целевую позицию (например, 2000 шагов)
  stepper.move(5);
}

void loop() {
  // Метод run() должен вызываться как можно чаще в цикле loop()
  // Он рассчитывает импульсы с учетом заданной скорости и ускорения
  stepper.run();
  if (stepper.distanceToGo() == 0) {
    delay(1000); // пауза 1 секунда
    stepper.move(-stepper.currentPosition()); // едем в обратную сторону
  }
}
