import sys
import argparse
from clients.wikipedia_client import WikipediaClient
from clients.weather_client import WeatherClient
from services.city_info_service import CityInfoService
from file_writer import write_city_file


def main(service=None, writer=None):
    parser = argparse.ArgumentParser(description="Fetch city summary and temperature.")
    parser.add_argument("city", nargs="+", help="City name")
    args = parser.parse_args()

    city = " ".join(args.city)

    if service is None:
        service = CityInfoService(WikipediaClient(), WeatherClient())
    if writer is None:
        writer = write_city_file

    result = service.get_city_info(city)

    if result.status_code != 200:
        print(f"Error {result.status_code}: {result.message}")
        sys.exit(1)

    filename = writer(result.data.city, result.data.summary, result.data.temperature_celsius)
    print(f"File created: {filename}")
    sys.exit(0)


if __name__ == "__main__":
    main()