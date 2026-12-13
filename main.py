"""Entry point for Adeeb Management System."""
from app.database import initialize_database
from app.ui.main_window import run_app


def main() -> None:
    initialize_database()
    run_app()


if __name__ == "__main__":
    main()
