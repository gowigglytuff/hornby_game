import cProfile
import pstats

from game_controller import Game
from load import init_game
import pygame

pygame.init()
g = Game()  # type: Game


def main():
    init_game(g)
    run_game_loop()


def run_game_loop():
    # profiler = cProfile.Profile()
    # profiler.enable()
    while g.game_running:

        if g.delay:
            pass

        else:
            for event in pygame.event.get():
                if event.type in [pygame.KEYDOWN, pygame.KEYUP, pygame.QUIT]:
                    g.events_manager.parse_input_event(event)

                if event.type in [pygame.MOUSEBUTTONDOWN]:
                    g.events_manager.parse_input_event(event)

                if event.type in g.events_manager.timer_list:
                    g.events_manager.parse_input_event(event)

            g.events_manager.parse_delayed_procks()
            pygame.display.flip()
            g.game_controller.update_view()
            g.game_view.tick()
    # profiler.disable()
    # stats = pstats.Stats(profiler).sort_stats('cumtime')
    # stats.print_stats(15)


if __name__ == "__main__":

    main()

