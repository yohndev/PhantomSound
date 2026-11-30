from src.engine import PhantomEngine
from src.controller import PhantomController


def main():
    controller = PhantomController()
    engine = PhantomEngine(controller)
    engine.run()


if __name__ == "__main__":
    main()
