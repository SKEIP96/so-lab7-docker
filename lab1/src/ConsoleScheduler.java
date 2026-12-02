import java.time.LocalTime;
import java.time.format.DateTimeFormatter;
import java.util.Timer;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.TimeUnit;

/**
 * Консольный запуск логики лабораторной 1 внутри Linux-контейнера.
 *
 * Исходный SchedulerApp использует JavaFX и графическое окно. В Docker Desktop
 * Linux-контейнер не имеет дисплея, поэтому GUI не запускается.
 *
 * Этот класс повторяет те же три сценария, что и SchedulerController:
 * периодический таймер, задача с задержкой и будильник.
 * Для сообщений используется исходный класс MessageTask.
 */
public class ConsoleScheduler {
    private static final DateTimeFormatter TIME = DateTimeFormatter.ofPattern("HH:mm:ss");

    public static void main(String[] args) throws Exception {
        System.out.println("Лабораторная 1: планировщик процессов");
        System.out.println("Режим: консоль в Docker (без JavaFX GUI)");
        System.out.println("Причина: исходная программа зависит от графического интерфейса JavaFX");
        System.out.println();

        CountDownLatch done = new CountDownLatch(1);

        Timer periodicTimer = new Timer("periodic", true);
        Timer delayTimer = new Timer("delay", true);
        Timer alarmTimer = new Timer("alarm", true);

        log("Период 2000 мс");
        periodicTimer.scheduleAtFixedRate(new MessageTask("Периодический сигнал", ConsoleScheduler::log), 0, 2000);

        log("Задержка 3 сек");
        delayTimer.schedule(new MessageTask("Прошло 3 сек", ConsoleScheduler::log), 3000);

        log("Будильник через 5 сек");
        alarmTimer.schedule(new MessageTask("Будильник сработал", ConsoleScheduler::log), 5000);

        if (!done.await(8, TimeUnit.SECONDS)) {
            periodicTimer.cancel();
            delayTimer.cancel();
            alarmTimer.cancel();
            log("Демонстрация завершена");
        }
    }

    static void log(String text) {
        System.out.println("[" + LocalTime.now().format(TIME) + "] " + text);
    }
}
