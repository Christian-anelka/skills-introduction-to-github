
import asyncio
from mavsdk import System

async def stream_telemetry(drone):
    """Параллельная функция, которая только выводит данные в консоль"""
    try:
        # Корректно подписываемся на поток позиции
        async for pos in drone.telemetry.position():
            alt = pos.relative_altitude_m
            
            # Чтобы не ломать код бесконечными генераторами батареи и скорости,
            # в простых скриптах можно безопасно брать последнее значение из встроенного кэша MAVSDK,
            # либо использовать асинхронный итератор. Для простоты выведем пока высоту:
            print(f"[Телеметрия] Высота: {alt:.2f} м")
            
            # Задержка, чтобы не спамить в консоль слишком часто
            await asyncio.sleep(0.5)
    except asyncio.CancelledError:
        # Этот блок сработает, когда мы принудительно остановим задачу
        pass

async def flight_mission():
    drone = System()
    # В симуляторе PX4 порт 14540, в DJI/остальных может быть serial или другой порт
    await drone.connect(system_address="udp://:14540")
    print("Подключение...")

    async for state in drone.core.connection_state():
        if state.is_connected:
            print("Дрон подключён!")
            break

    # ЗАПУСКАЕМ ТЕЛЕМЕТРИЮ В ФОНЕ (она не будет блокировать основной код)
    telemetry_task = asyncio.create_task(stream_telemetry(drone))

    print("\n--- Начало миссии ---")
    
    print("Включаем моторы...")
    await drone.action.arm()

    print("Взлетаем!")
    await drone.action.takeoff()

    # Ждем 5 секунд, пока дрон висит в воздухе
    print("Дрон кайфует в воздухе...")
    await asyncio.sleep(5)

    print("Приземляемся...")
    await drone.action.land()
    
    # Ждем окончательной посадки перед завершением программы
    await asyncio.sleep(4) 

    # Останавливаем фоновую задачу телеметрии
    telemetry_task.cancel()
    print("Миссия завершена успешно!")

if __name__ == "__main__":
    asyncio.run(flight_mission())

