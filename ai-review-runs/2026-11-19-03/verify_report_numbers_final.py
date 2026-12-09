"""Retry the saved-report number verification under a new attempt number."""
from verify_report_numbers import main


if __name__ == '__main__':
    raise SystemExit(main(default_attempt=2))
