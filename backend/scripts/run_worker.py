"""Run with: python -m backend.scripts.run_worker"""

from backend.app.workers.scan_worker import run_forever


def main() -> None:
    run_forever()


if __name__ == "__main__":
    main()
