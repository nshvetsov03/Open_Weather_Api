import requests
import json
from datetime import datetime


class WeatherAnalyzer:
    def __init__(self):
        self.api_url = 'https://api.openweathermap.org/data/2.5/weather'
        self.cities_data = []

    def add_city_data(self, city_data):
        self.cities_data.append(city_data)

    def find_coldest_city(self):
        if not self.cities_data:
            return None

        coldest = self.cities_data[0]
        for city in self.cities_data:
            if city['temperature'] < coldest['temperature']:
                coldest = city
        return coldest

    def find_warmest_city(self):
        if not self.cities_data:
            return None

        warmest = self.cities_data[0]
        for city in self.cities_data:
            if city['temperature'] > warmest['temperature']:
                warmest = city
        return warmest

    def find_rainy_cities(self):
        rainy_cities = []

        for city in self.cities_data:
            weather_desc = city['weather'].lower()

            is_rainy = False
            rain_words = ['дождь', 'ливень', 'drizzle', 'rain', 'shower']

            for word in rain_words:
                if word in weather_desc:
                    is_rainy = True
                    break

            if is_rainy:
                rainy_cities.append(city)

        return rainy_cities

    def get_weather(self, city_name, api_key):
        params = {
            'q': city_name,
            'appid': api_key,
            'units': 'metric',
            'lang': 'ru'
        }

        try:
            response = requests.get(self.api_url, params=params, timeout=10)

            if response.status_code == 200:
                return response.json()
            elif response.status_code == 404:
                print(f"Город '{city_name}' не найден")
            elif response.status_code == 401:
                print("Неверный API ключ")
            else:
                print(f"Ошибка сервера: {response.status_code}")

        except requests.exceptions.Timeout:
            print("Сервер не отвечает")
        except requests.exceptions.ConnectionError:
            print("Нет соединения с интернетом")
        except Exception as e:
            print(f"Произошла ошибка: {e}")

        return None

    def give_recommendation(self):
        if not self.cities_data:
            return "Нет данных для рекомендации"

        warmest = self.find_warmest_city()
        coldest = self.find_coldest_city()
        rainy_cities = self.find_rainy_cities()

        if warmest['temperature'] > 25:
            return f"👍 Отличная погода в {warmest['city']} - {warmest['temperature']}°C"

        if coldest['temperature'] < 0:
            return "🧊 Холодно везде. Оденьтесь теплее!"

        if len(rainy_cities) == len(self.cities_data):
            return "☔ Везде дождь. Возьмите зонт"

        if rainy_cities:
            dry_cities = []
            for city in self.cities_data:
                if city not in rainy_cities:
                    dry_cities.append(city)

            if dry_cities:
                best_city = dry_cities[0]
                for city in dry_cities:
                    if city['temperature'] > best_city['temperature']:
                        best_city = city
                return f"👍 В {best_city['city']} нет дождя и {best_city['temperature']}°C"

        return f"Погода нормальная. Самый теплый - {warmest['city']}"

    def save_results(self):
        if not self.cities_data:
            return

        results = {
            'time': datetime.now().strftime("%d.%m.%Y %H:%M"),
            'cities': self.cities_data,
            'coldest_city': self.find_coldest_city(),
            'warmest_city': self.find_warmest_city(),
            'rainy_cities': self.find_rainy_cities(),
            'recommendation': self.give_recommendation()
        }

        try:
            with open('weather_results.json', 'w', encoding='utf-8') as file:
                json.dump(results, file, ensure_ascii=False, indent=2)
            print(f"Результаты сохранены в weather_results.json")
        except:
            print("Ошибка при сохранении файла")

    def main(self):
        print("=" * 50)
        print("АНАЛИЗАТОР ПОГОДЫ В ГОРОДАХ")
        print("=" * 50)

        api_key = input('Введите API ключ: ').strip()
        if not api_key:
            print("API ключ не введен")
            return

        try:
            city_count = int(input('Сколько городов сравнить? '))
        except ValueError:
            print("Нужно ввести число")
            return

        for i in range(city_count):
            print(f"\nГород {i + 1} из {city_count}")

            city_name = input('Название города: ').strip()
            if not city_name:
                print("Пропускаем пустое название")
                continue

            print(f"Запрашиваю погоду для {city_name}...")

            weather_data = self.get_weather(city_name, api_key)

            if weather_data is None:
                print(f"Не удалось получить данные для {city_name}")
                continue

            city = weather_data['name']
            country_code = weather_data['sys']['country']
            temperature = weather_data['main']['temp']
            weather_desc = weather_data['weather'][0]['description']

            print(f"Получено: {city} ({country_code})")
            print(f"Температура: {temperature:.1f}°C")
            print(f"Погода: {weather_desc}")

            city_info = {
                'city': city,
                'country_code': country_code,
                'temperature': temperature,
                'weather': weather_desc
            }

            self.add_city_data(city_info)

        if not self.cities_data:
            print("\nНе получено данных ни по одному городу")
            return

        print("\n" + "=" * 50)
        print("РЕЗУЛЬТАТЫ:")
        print("=" * 50)

        print("\nИсследованные города:")
        for i, city in enumerate(self.cities_data, 1):
            print(f"{i}. {city['city']} ({city['country_code']})")
            print(f"   {city['temperature']:.1f}°C, {city['weather']}")

        coldest = self.find_coldest_city()
        print(f"\nСамый холодный город:")
        print(f"{coldest['city']} - {coldest['temperature']:.1f}°C")

        warmest = self.find_warmest_city()
        print(f"\nСамый теплый город:")
        print(f"{warmest['city']} - {warmest['temperature']:.1f}°C")

        rainy = self.find_rainy_cities()
        print(f"\nГорода с дождем ({len(rainy)}):")
        if rainy:
            for city in rainy:
                print(f"- {city['city']}: {city['weather']}")
        else:
            print("Нет")

        print(f"\nРекомендация:")
        print(self.give_recommendation())

        self.save_results()


if __name__ == "__main__":
    app = WeatherAnalyzer()
    app.main()