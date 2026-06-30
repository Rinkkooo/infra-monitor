from src.main import EXIT_CODES, get_overall_health


def test_overall_health_ok():
    statuses = ["OK", "OK", "OK"]

    assert get_overall_health(statuses) == "OK"


def test_overall_health_warning():
    statuses = ["OK", "WARNING", "OK"]

    assert get_overall_health(statuses) == "WARNING"


def test_overall_health_critical():
    statuses = ["OK", "WARNING", "CRITICAL"]

    assert get_overall_health(statuses) == "CRITICAL"


def test_exit_codes_are_deterministic():
    assert EXIT_CODES == {
        "OK": 0,
        "WARNING": 1,
        "CRITICAL": 2,
    }
