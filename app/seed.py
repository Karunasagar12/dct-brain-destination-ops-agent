from __future__ import annotations

from app.db import init_db, reset_demo_data
from app.workflows.destination_ops import run_yas_scenario


def main() -> None:
    init_db()
    reset_demo_data()
    result = run_yas_scenario(persist=True)
    print(f"Seeded case: {result['case']['title']} ({result['case']['confidence']})")


if __name__ == "__main__":
    main()
