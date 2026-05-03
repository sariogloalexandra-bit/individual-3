from flask import Flask, request, render_template_string
import requests

app = Flask(__name__)

HTML = """
<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="UTF-8">
    <title>Сайт о погоде</title>
    <style>
        body {
            margin: 0;
            font-family: Arial, sans-serif;
            background: linear-gradient(135deg, #74ebd5, #9face6);
            min-height: 100vh;
            display: flex;
            justify-content: center;
            align-items: center;
        }

        .container {
            background: white;
            width: 90%;
            max-width: 500px;
            padding: 30px;
            border-radius: 20px;
            box-shadow: 0 8px 25px rgba(0,0,0,0.2);
            text-align: center;
        }

        h1 {
            margin-bottom: 20px;
            color: #333;
        }

        form {
            margin-bottom: 20px;
        }

        input[type="text"] {
            width: 70%;
            padding: 12px;
            border: 2px solid #ccc;
            border-radius: 10px;
            font-size: 16px;
            outline: none;
        }

        input[type="text"]:focus {
            border-color: #6c63ff;
        }

        button {
            padding: 12px 18px;
            border: none;
            background: #6c63ff;
            color: white;
            border-radius: 10px;
            font-size: 16px;
            cursor: pointer;
            margin-left: 8px;
        }

        button:hover {
            background: #574fd6;
        }

        .weather-box {
            margin-top: 20px;
            background: #f8f9ff;
            border-radius: 15px;
            padding: 20px;
        }

        .temp {
            font-size: 42px;
            font-weight: bold;
            color: #333;
        }

        .info {
            font-size: 18px;
            color: #555;
            margin: 8px 0;
        }

        .error {
            color: red;
            font-weight: bold;
            margin-top: 15px;
        }

        .footer {
            margin-top: 20px;
            color: #777;
            font-size: 14px;
        }

        .emoji {
            font-size: 40px;
            margin-bottom: 10px;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>🌦️ Сайт о погоде</h1>
        <form method="POST">
            <input type="text" name="city" placeholder="Введите город..." required>
            <button type="submit">Узнать</button>
        </form>

        {% if weather %}
        <div class="weather-box">
            <div class="emoji">{{ weather.emoji }}</div>
            <div class="info"><b>Город:</b> {{ weather.city }}</div>
            <div class="temp">{{ weather.temperature }}°C</div>
            <div class="info"><b>Погода:</b> {{ weather.description }}</div>
            <div class="info"><b>Скорость ветра:</b> {{ weather.wind }} км/ч</div>
        </div>
        {% endif %}

        {% if error %}
        <div class="error">{{ error }}</div>
        {% endif %}

        <div class="footer">Данные: Open-Meteo</div>
    </div>
</body>
</html>
"""

def get_weather_description(code):
    weather_codes = {
        0: ("Ясно", "☀️"),
        1: ("Преимущественно ясно", "🌤️"),
        2: ("Переменная облачность", "⛅"),
        3: ("Пасмурно", "☁️"),
        45: ("Туман", "🌫️"),
        48: ("Изморозь", "🌫️"),
        51: ("Слабая морось", "🌦️"),
        53: ("Морось", "🌦️"),
        55: ("Сильная морось", "🌧️"),
        61: ("Слабый дождь", "🌦️"),
        63: ("Дождь", "🌧️"),
        65: ("Сильный дождь", "⛈️"),
        71: ("Слабый снег", "🌨️"),
        73: ("Снег", "❄️"),
        75: ("Сильный снег", "❄️"),
        80: ("Ливень", "🌧️"),
        81: ("Сильный ливень", "⛈️"),
        82: ("Очень сильный ливень", "⛈️"),
        95: ("Гроза", "⚡"),
        96: ("Гроза с градом", "⛈️"),
        99: ("Сильная гроза с градом", "⛈️")
    }
    return weather_codes.get(code, ("Неизвестно", "🌍"))

def get_coordinates(city):
    url = "https://geocoding-api.open-meteo.com/v1/search"
    params = {
        "name": city,
        "count": 1,
        "language": "ru",
        "format": "json"
    }

    response = requests.get(url, params=params, timeout=10)
    data = response.json()

    if "results" in data and len(data["results"]) > 0:
        result = data["results"][0]
        return {
            "name": result["name"],
            "country": result.get("country", ""),
            "latitude": result["latitude"],
            "longitude": result["longitude"]
        }
    return None

def get_weather(lat, lon):
    url = "https://api.open-meteo.com/v1/forecast"
    params = {
        "latitude": lat,
        "longitude": lon,
        "current_weather": "true",
        "timezone": "auto"
    }

    response = requests.get(url, params=params, timeout=10)
    data = response.json()

    if "current_weather" in data:
        current = data["current_weather"]
        description, emoji = get_weather_description(current["weathercode"])
        return {
            "temperature": current["temperature"],
            "wind": current["windspeed"],
            "description": description,
            "emoji": emoji
        }
    return None

@app.route("/", methods=["GET", "POST"])
def home():
    weather = None
    error = None

    if request.method == "POST":
        city = request.form.get("city", "").strip()

        if city:
            try:
                location = get_coordinates(city)

                if location:
                    weather_data = get_weather(location["latitude"], location["longitude"])

                    if weather_data:
                        weather = {
                            "city": f"{location['name']}, {location['country']}",
                            "temperature": weather_data["temperature"],
                            "wind": weather_data["wind"],
                            "description": weather_data["description"],
                            "emoji": weather_data["emoji"]
                        }
                    else:
                        error = "Не удалось получить данные о погоде."
                else:
                    error = "Город не найден. Попробуй другое название."
            except Exception:
                error = "Ошибка подключения. Проверь интернет."

    return render_template_string(HTML, weather=weather, error=error)

if __name__ == "__main__":
    print("Сайт запущен! Открой в браузере: http://127.0.0.1:5000")
    app.run(debug=False, use_reloader=False)
