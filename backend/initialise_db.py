from backend.database import init_db
from backend.seed import seed_sources


def initialise_db():
    init_db()
    seed_sources()


if __name__ == "__main__":
    initialise_db()
