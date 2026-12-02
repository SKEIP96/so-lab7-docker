# Лабораторная 1 — планировщик процессов.
# Исходники JavaFX сохранены, но GUI в Linux-контейнере не запускается:
# нет графического дисплея и JavaFX runtime. Контейнер демонстрирует
# ту же логику таймеров через ConsoleScheduler и исходный MessageTask.
FROM eclipse-temurin:21-jdk-alpine

LABEL org.opencontainers.image.title="lab7-lab1-scheduler" \
      org.opencontainers.image.version="1.0" \
      org.opencontainers.image.description="Lab 1 process scheduler console demo"

WORKDIR /app

COPY pom.xml ./pom.xml
COPY src/ ./src/

# Компилируем только консольные классы. JavaFX-классы остаются в образе для проверки.
RUN javac -d out src/MessageTask.java src/ConsoleScheduler.java \
    && mkdir -p /app/original \
    && cp src/SchedulerApp.java src/SchedulerController.java src/SoundTask.java src/scheduler.fxml /app/original/

WORKDIR /app

CMD ["java", "-cp", "out", "ConsoleScheduler"]
