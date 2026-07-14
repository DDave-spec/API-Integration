import requests

GEOCODE_URL = "https://geocoding-api.open-meteo.com/v1/search"
WEATHER_URL = "https://api.open-meteo.com/v1/forecast"
CRYPTO_URL = "https://api.coingecko.com/api/v3/simple/price"

# Friendly aliases so users can type "btc" instead of "bitcoin".
COIN_ALIASES = {
    "btc": "bitcoin", "eth": "ethereum", "sol": "solana",
    "doge": "dogecoin", "xrp": "ripple", "ada": "cardano",
    "bnb": "binancecoin", "ltc": "litecoin",
}

# Open-Meteo returns a numeric weather_code; this maps it to plain English.
WEATHER_CODES = {
    0: "Clear sky", 1: "Mainly clear", 2: "Partly cloudy", 3: "Overcast",
    45: "Fog", 48: "Depositing rime fog",
    51: "Light drizzle", 53: "Moderate drizzle", 55: "Dense drizzle",
    61: "Slight rain", 63: "Moderate rain", 65: "Heavy rain",
    71: "Slight snow", 73: "Moderate snow", 75: "Heavy snow",
    80: "Slight rain showers", 81: "Moderate rain showers", 82: "Violent rain showers",
    95: "Thunderstorm", 96: "Thunderstorm with slight hail", 99: "Thunderstorm with heavy hail",
}


def get_coordinates(city_name):
    """Look up latitude/longitude for a city name. Returns a dict or None."""
    params = {"name": city_name, "count": 1}

    try:
        response = requests.get(GEOCODE_URL, params=params, timeout=10)
        response.raise_for_status()
    except requests.exceptions.ConnectionError:
        print("❌ Could not connect. Check your internet connection.")
        return None
    except requests.exceptions.Timeout:
        print("❌ The request timed out. Please try again.")
        return None
    except requests.exceptions.HTTPError as e:
        print(f"❌ Geocoding API returned an error: {e}")
        return None

    try:
        data = response.json()
    except ValueError:
        print("❌ Received an invalid (non-JSON) response from the API.")
        return None

    results = data.get("results")
    if not results:
        print(f"❌ No location found for '{city_name}'. Check the spelling and try again.")
        return None

    place = results[0]
    return {
        "name": place["name"],
        "country": place.get("country", "Unknown"),
        "lat": place["latitude"],
        "lon": place["longitude"],
    }


def get_weather(lat, lon):
    """Fetch current weather for given coordinates. Returns a dict or None."""
    params = {
        "latitude": lat,
        "longitude": lon,
        "current": "temperature_2m,relative_humidity_2m,wind_speed_10m,weather_code",
    }

    try:
        response = requests.get(WEATHER_URL, params=params, timeout=10)
        response.raise_for_status()
    except requests.exceptions.ConnectionError:
        print("❌ Could not connect. Check your internet connection.")
        return None
    except requests.exceptions.Timeout:
        print("❌ The request timed out. Please try again.")
        return None
    except requests.exceptions.HTTPError as e:
        print(f"❌ Weather API returned an error: {e}")
        return None

    try:
        data = response.json()
    except ValueError:
        print("❌ Received an invalid (non-JSON) response from the API.")
        return None

    current = data.get("current")
    if not current:
        print("❌ Weather data was missing from the response.")
        return None

    return current


def display_weather(place, weather):
    """Print the weather data in a user-friendly format."""
    condition = WEATHER_CODES.get(weather.get("weather_code"), "Unknown conditions")

    print("\n" + "=" * 40)
    print(f"  Weather in {place['name']}, {place['country']}")
    print("=" * 40)
    print(f"  Condition:   {condition}")
    print(f"  Temperature: {weather.get('temperature_2m')}°C")
    print(f"  Humidity:    {weather.get('relative_humidity_2m')}%")
    print(f"  Wind speed:  {weather.get('wind_speed_10m')} km/h")
    print("=" * 40 + "\n")


def get_crypto_price(coin_name, vs_currency="usd"):
    """Fetch current price + 24h change for a coin. Returns a dict or None."""
    coin_id = COIN_ALIASES.get(coin_name.lower(), coin_name.lower())
    params = {
        "ids": coin_id,
        "vs_currencies": vs_currency,
        "include_24hr_change": "true",
    }

    try:
        response = requests.get(CRYPTO_URL, params=params, timeout=10)
        response.raise_for_status()
    except requests.exceptions.ConnectionError:
        print("❌ Could not connect. Check your internet connection.")
        return None
    except requests.exceptions.Timeout:
        print("❌ The request timed out. Please try again.")
        return None
    except requests.exceptions.HTTPError as e:
        print(f"❌ Crypto API returned an error: {e}")
        return None

    try:
        data = response.json()
    except ValueError:
        print("❌ Received an invalid (non-JSON) response from the API.")
        return None

    if coin_id not in data:
        print(f"❌ No price found for '{coin_name}'. Check the coin name (e.g. bitcoin, eth, dogecoin).")
        return None

    info = data[coin_id]
    return {
        "id": coin_id,
        "currency": vs_currency.upper(),
        "price": info.get(vs_currency),
        "change_24h": info.get(f"{vs_currency}_24h_change"),
    }


def display_crypto(coin):
    """Print the cryptocurrency price data in a user-friendly format."""
    change = coin["change_24h"]
    arrow = "▲" if (change or 0) >= 0 else "▼"

    print("\n" + "=" * 40)
    print(f"  {coin['id'].capitalize()} Price")
    print("=" * 40)
    print(f"  Price:        {coin['price']} {coin['currency']}")
    if change is not None:
        print(f"  24h change:   {arrow} {change:.2f}%")
    else:
        print("  24h change:   Not available")
    print("=" * 40 + "\n")


def run_weather():
    city = input("Enter a city name: ").strip()

    if not city:
        print("❌ City name cannot be empty.")
        return

    place = get_coordinates(city)
    if place is None:
        return

    weather = get_weather(place["lat"], place["lon"])
    if weather is None:
        return

    display_weather(place, weather)


def run_crypto():
    coin_name = input("Enter a coin name or symbol (e.g. bitcoin, eth): ").strip()

    if not coin_name:
        print("❌ Coin name cannot be empty.")
        return

    coin = get_crypto_price(coin_name)
    if coin is None:
        return

    display_crypto(coin)


def main():
    print("What would you like to check?")
    print("  1. Weather")
    print("  2. Cryptocurrency price")
    choice = input("Enter 1 or 2: ").strip()

    if choice == "1":
        run_weather()
    elif choice == "2":
        run_crypto()
    else:
        print("❌ Invalid choice. Please enter 1 or 2.")


if __name__ == "__main__":
    main()