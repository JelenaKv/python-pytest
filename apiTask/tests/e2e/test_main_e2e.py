import subprocess
import sys
import pytest
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent.parent.parent
MAIN_PY = PROJECT_ROOT / "src" / "main.py"


def run(args, cwd):
    return subprocess.run(
        [sys.executable, str(MAIN_PY)] + args,
        capture_output=True,
        text=True,
        cwd=cwd
    )


@pytest.mark.e2e
def test_multiword_city_creates_file(tmp_path):
    result = run(["Velika", "Gorica"], cwd=tmp_path)

    assert result.returncode == 0
    assert "File created: Velika_Gorica.txt" in result.stdout
    assert (tmp_path / "Velika_Gorica.txt").exists()


@pytest.mark.e2e
def test_unicode_city_creates_file(tmp_path):
    result = run(["Zürich"], cwd=tmp_path)

    assert result.returncode == 0
    assert "File created: Zürich.txt" in result.stdout
    assert (tmp_path / "Zürich.txt").exists()


@pytest.mark.e2e
def test_disambiguation_city_returns_409(tmp_path):
    result = run(["Springfield"], cwd=tmp_path)

    assert result.returncode == 1
    assert "Error 409" in result.stdout
    assert not any(tmp_path.iterdir())


@pytest.mark.e2e
def test_special_characters_returns_400(tmp_path):
    result = run(["!@#$%"], cwd=tmp_path)

    assert result.returncode == 1
    assert "Error 400" in result.stdout
    assert not any(tmp_path.iterdir())


@pytest.mark.e2e
def test_nyc_returns_404(tmp_path):
    result = run(["NYC"], cwd=tmp_path)

    assert result.returncode == 1
    assert "Error 404" in result.stdout
    assert not any(tmp_path.iterdir())


@pytest.mark.e2e
def test_sao_paulo_creates_file(tmp_path):
    result = run(["São", "Paulo"], cwd=tmp_path)

    assert result.returncode == 0
    assert "File created: São_Paulo.txt" in result.stdout
    assert (tmp_path / "São_Paulo.txt").exists()


@pytest.mark.e2e
def test_digits_only_returns_400(tmp_path):
    result = run(["12345"], cwd=tmp_path)

    assert result.returncode == 1
    assert "Error 400" in result.stdout
    assert not any(tmp_path.iterdir())


@pytest.mark.e2e
def test_nonexistent_city_returns_404(tmp_path):
    result = run(["Xyzabcnonexistentcity"], cwd=tmp_path)

    assert result.returncode == 1
    assert "Error 404" in result.stdout
    assert not any(tmp_path.iterdir())