import textwrap


def write_city_file(city: str, summary: str, temperature_celsius: float, width: int = 75) -> str:
    safe_city = city.strip().replace(" ", "_")

    filename = f"{safe_city}.txt"

    wrapped_text = textwrap.fill(summary, width=int(width))

    with open(filename, "w", encoding="utf-8") as f:
        f.write(wrapped_text)
        f.write(f"\n\nCurrent temperature in {city} is {temperature_celsius} degrees Celsius.")

    return filename