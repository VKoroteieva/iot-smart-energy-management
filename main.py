from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import random
from datetime import datetime

app = FastAPI()

# Виправлення помилки "Offline" (CORS)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# База даних у пам'яті (останні 20 записів)
db = []

@app.get("/")
def read_root():
    return {"status": "Smart Home Energy System is Running", "version": "1.0"}

# 1. IoT Телеметрія: імітація датчиків
@app.get("/api/telemetry")
def get_telemetry():
    # Симуляція сонячної панелі (вдень працює, вночі 0)
    current_hour = datetime.now().hour
    if 6 <= current_hour <= 18:
        solar = random.randint(300, 900)
    else:
        solar = 0
        
    # Симуляція споживання будинку
    consumption = random.randint(200, 600)
    
    data = {
        "time": datetime.now().strftime("%H:%M:%S"),
        "solar_gen": solar,
        "house_usage": consumption,
        "net_grid": consumption - solar  # Різниця: скільки беремо з мережі
    }
    
    db.append(data)
    if len(db) > 20: 
        db.pop(0)
        
    return data

# 2. Аналітика та AI: порада для користувача
@app.get("/api/forecast")
def get_forecast():
    if not db:
        return {"advice": "Чекаємо на дані..."}
    
    # Беремо останній показник
    latest = db[-1]
    
    if latest["solar_gen"] > latest["house_usage"]:
        advice = "☀️ Зараз ідеальний час для прання або зарядки авто (енергія безкоштовна)!"
    elif latest["solar_gen"] > 0:
        advice = "⛅ Сонце світить, але споживання вище. Вимкніть зайві прилади."
    else:
        advice = "🌙 Нічний режим. Використовуйте енергію лише за потреби."
        
    return {
        "forecast": "Sunny" if latest["solar_gen"] > 400 else "Cloudy/Night",
        "advice": advice,
        "efficiency": "High" if latest["net_grid"] <= 0 else "Low"
    }