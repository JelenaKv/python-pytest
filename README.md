
## Task 1 – API Application

The application accepts a city name as input and generates a text file:

```
<city>.txt
```

The file contains:
- a short summary about the city retrieved from the Wikipedia API
- the current temperature retrieved from the OpenWeather API

### Prerequisites

- Python 3.x
- OpenWeather API key

### Configuration

Create a `.env` file inside the `apiTask` folder based on the provided `.env.example`:

```bash
cp .env.example .env
```

Then open `.env` and add your API key:

```
OPENWEATHER_API_KEY=your_key_here
```

### Installation

```bash
cd apiTask
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### Usage

```bash
python3 src/main.py Zagreb
```

---

## Task 2 – Tests

Make sure you are inside the `apiTask` folder with the virtual environment activated:

```bash
cd apiTask
source venv/bin/activate
```

### 2.1 Unit Tests

```bash
pytest --cov=src --cov-report=term-missing tests/unit/
```

### 2.2 Integration Tests

```bash
pytest tests/integration/ -v
```

### 2.3 End-to-End Tests

```bash
pytest tests/e2e/ -v
```

> Integration and end-to-end tests require an active internet connection and valid API keys.

### Run Tests by Marker

```bash
pytest -m unit
pytest -m integration
pytest -m e2e
```