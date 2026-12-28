import copy
import math
from functools import partial
from typing import TYPE_CHECKING

import pygame

from animations_page_view_page import CameraPanAnimation, Action, PlayerSlideAnimation
from definitions import Direction, GameSettings, Modes
from menu_ghosts_data_page import StartMenuGhost, OutfitMenuGhost, MapMenuGhost, GuideMenuGhost, MenuGhost, SceneDialogueMenuGhost
from scenes import Scene

if TYPE_CHECKING:
    from game_controller import GameController, BuilderController, Controller, DelayedProck, SceneStep


class KeyboardManager(object):
    def __init__(self, gc):
        self.gc = gc  # type: Controller

    def parse_key_input(self, event_type, key, event):
        if event_type == pygame.KEYDOWN:
            if key == pygame.K_RIGHT:
                pass

            if key == pygame.K_LEFT:
                pass
            if key == pygame.K_DOWN:
                pass
            if key == pygame.K_UP:
                pass
            if key == pygame.K_RETURN:
                self.key_return_pressed()

            if key == pygame.K_SPACE:
                self.key_space_pressed()

            if key == pygame.K_LCTRL:
                self.key_control_pressed()

            if key == pygame.K_TAB:
                self.key_tab_pressed()

            if key == pygame.K_LSHIFT:
                self.key_lshift_pressed()

            if key == pygame.K_CAPSLOCK:
                self.key_caps_pressed()

        elif event_type == pygame.KEYUP:
            if key == pygame.K_RIGHT:
                pass
            if key == pygame.K_LEFT:
                pass
            if key == pygame.K_DOWN:
                pass
            if key == pygame.K_UP:
                pass
            if key == pygame.K_RETURN:
                self.key_return_released()

            if key == pygame.K_SPACE:
                self.key_space_released()

            if key == pygame.K_LCTRL:
                self.key_control_released()

            if key == pygame.K_LSHIFT:
                self.key_lshift_released()

            if key == pygame.K_CAPSLOCK:
                self.key_caps_released()

        elif event_type == pygame.MOUSEBUTTONDOWN:
            pass
    # region KEYS
    def key_return_pressed(self):
        pass

    def key_space_pressed(self):
        pass

    def key_control_pressed(self):
        pass

    def key_tab_pressed(self):
        pass

    def key_lshift_pressed(self):
        pass

    def key_alt_pressed(self):
        pass

    def key_alt_release(self):
        pass

    def key_caps_pressed(self):
        pass

    def key_direction_released(self, direction):
        pass

    def key_return_released(self):
        pass

    def key_space_released(self):
        pass

    def key_control_released(self):
        pass

    def key_lshift_released(self):
        pass

    def key_caps_released(self):
        pass
    # endregion


class InGameKeyboardManager(KeyboardManager):
    ID = "InGame"

    def __init__(self, gc):
        super().__init__(gc)
        self.gc = gc  # type: GameController
        self.press_function_dict = {"up": [partial(self.key_direction_pressed, pygame.K_UP)],
                                    "down": [partial(self.key_direction_pressed, pygame.K_DOWN)],
                                    "right": [partial(self.key_direction_pressed, pygame.K_RIGHT)],
                                    "left": [partial(self.key_direction_pressed, pygame.K_LEFT)],
                                    "return": [self.gc.clear_key_down_cue, self.gc.player_interact, self.gc.gs.produce_player_coords],
                                    "space": [self.gc.snap_photo],
                                    "a": [self.gc.activate_mermaid_crown],
                                    "x": [],
                                    "c": [],
                                    "v": [self.gc.toggle_on_view_window],
                                    "s": [self.gc.activate_ghost_eye],
                                    "1": [partial(self.gc.menu_controller.set_menu, "character_assembly_menu", None)],
                                    "2": [self.gc.switch_with_character_in_front_of_you],
                                    "left ctrl": [self.gc.clear_key_down_cue, self.gc.menu_controller.set_start_menu],
                                    "right ctrl": [self.gc.clear_key_down_cue, self.gc.menu_controller.set_start_menu],
                                    "[0]": [self.gc.enter_builder_mode],
                                    "left shift": [self.key_lshift_pressed],
                                    "right shift": [self.key_rshift_pressed],
                                    "escape": [],
                                    "tab": [self.gc.use_selected_tool],
                                    "caps lock": [self.gc.close_game]}
        self.release_function_dict = {"up": [partial(self.key_direction_released, pygame.K_UP)],
                                      "down": [partial(self.key_direction_released, pygame.K_DOWN)],
                                      "right": [partial(self.key_direction_released, pygame.K_RIGHT)],
                                      "left": [partial(self.key_direction_released, pygame.K_LEFT)],
                                      "a": [self.gc.determine_mermaid_crown_end],
                                      "s": [self.gc.determine_ghost_eyes_end],
                                      "return": [],
                                      "space": [],
                                      "left ctrl": [],
                                      "left shift": [],
                                      "escape": [],
                                      "tab": [self.gc.end_selected_tool_use],
                                      "caps lock": []}


    def parse_key_input(self, event_type, key, event):
        if event_type == pygame.KEYDOWN:
            self.gc.add_to_held_key(key)

            if pygame.key.name(key) in self.press_function_dict.keys():
                self.key_pressed(key)

        elif event_type == pygame.KEYUP:
            self.gc.remove_from_held_key(key)

            if pygame.key.name(key) in self.release_function_dict.keys():
                self.key_released(key)

        elif event_type == pygame.MOUSEBUTTONDOWN:
            self.mouse_clicked(key, event.button)

    def mouse_clicked(self, click, button):
        self.gc.act_on_mouse_click(click, button)

    def key_direction_pressed(self, key):
        self.gc.key_down_queue = key

    def key_pressed(self, key):
        for item in self.press_function_dict[pygame.key.name(key)]:
            item()

    def key_released(self, key):
        for item in self.release_function_dict[pygame.key.name(key)]:
            item()

    def key_rshift_pressed(self):
        # self.gc.game_view.trigger_independent_animation("bird_disappear_animation")
        # player = self.gc.game_view.get_player_avatar()
        # player.spritesheet = self.gc.game_view.outfit_manager.lab
        # self.gc.menu_controller.set_menu(GuideMenuGhost.BASE, None)
        # self.gc.scene_manager.pan_camera(Direction.DOWN, 5)
        # self.gc.activate_mermaid_crown()
        # self.gc.scene_manager.play_scene(Scene(self.gc, [CameraPanAnimation(Direction.LEFT, 5), CameraPanAnimation(Direction.UP, 5)]))
        # self.gc.gs.gv.player_perform_animation("up_down", None)

        # character_talking_to_avatar = self.gc.gs.gv.get_feature_avatar("Cowboy_2")
        #
        # details = {"speaker_name": "Jane",
        #            "friendship_level": 3,
        #            "face_image": character_talking_to_avatar.face_image,
        #            "speaker_unique_name": "Jane",
        #            "phrase": ["Hi there, I hope that you're having an amazing day!"]}
        #
        # self.gc.menu_controller.set_menu(SceneDialogueMenuGhost.BASE, details)

        # def condition(gc):
        #     result = False
        #     if gc.gs.cc.check_clock_time(1, 10, 1, 10):
        #         result = True
        #     return result
        #
        # def reaction(gc):
        #
        # self.gc.game.game_events.add_delayed_prock(condition, reaction)
        # scene = Scene(self, [("animation", PlayerSlideAnimation(Direction.LEFT, 2, Direction.UP, 3))])
        # self.gc.scene_manager.play_scene(scene)


        # self.gc.scene_manager.initiate_scene("scene_2")
        # custom = CustomAction([("walk_left", Action.move(Direction.LEFT)), ("hold", ("release", None))])
        # scene_action = ("animation", CameraPanAnimation(direction_x, x_change))
        # self.gc.scene_manager.play_scene(Scene(self, [self.gc.held_step]))

        # self.gc.player_speak("shout", "Balloon!")
        # self.gc.actor_speak("Towhee_1627", "Shout", "TWEET!")

        # avatar = self.gc.gs.gv.get_feature_avatar("Jim_5")
        # ghost = self.gc.gs.get_feature_ghost("Jim_5")
        # details = {"speaker_name": "Jim_5",
        #            "friendship_level": 3,
        #            "actor_type": ghost.feature_subtype,
        #            "face_image": avatar.face_image,
        #            "speaker_unique_name": "Robot",
        #            "phrase": ["Hi there, I hope that you're having an amazing day!"]}
        #
        # self.gc.menu_controller.set_menu(QuizMenuGhost.BASE, details)
        #

        #
        # self.gc.position_manager.print_map_of_room()

        # rooms = ["Staging_Area", "Farmland", "Marsh", "Mountain"]
        # current_room = self.gc.gs.get_current_room().room_name
        # print(current_room)
        # ind = rooms.index(current_room)
        # ind += 1
        # if ind == 4:
        #     ind = 0
        # self.gc.view_room(rooms[ind])
        #
        # self.gc.gs.gv.set_camera_to_zero()

        # self.gc.switch_characters("Jim_5")

        self.gc.menu_controller.set_menu("character_assembly_menu", None)

        # self.gc.add_character_to_rooms_excel_sheet()

    def key_direction_released(self, key):
        if self.gc.key_down_queue == key:
            self.gc.key_down_queue = []


class BuilderKeyboardManager(KeyboardManager):
    ID = "Builder"

    def __init__(self, gc):
        super().__init__(gc)
        self.gc = gc  # type: BuilderController
        self.press_function_dict = {"up": [partial(self.key_direction_pressed, pygame.K_UP)],
                                    "down": [partial(self.key_direction_pressed, pygame.K_DOWN)],
                                    "right": [partial(self.key_direction_pressed, pygame.K_RIGHT)],
                                    "left": [partial(self.key_direction_pressed, pygame.K_LEFT)],
                                    "return": [],
                                    "space": [],
                                    "a": [partial(self.gc.menu_controller.set_menu, "objectives_completer_menu", None)],
                                    "x": [],
                                    "c": [self.gc.toggle_name_display_on],
                                    "v": [self.gc.toggle_on_view_window],
                                    "s": [],
                                    "[0]": [self.gc.enter_game_mode],
                                    "left ctrl": [],
                                    "right ctrl": [],
                                    "left shift": [partial(self.gc.menu_controller.set_menu, "room_select_menu", None)],
                                    "right shift": [self.key_rshift_pressed],
                                    "escape": [],
                                    "tab": [],
                                    "caps lock": [self.gc.close_game]}
        self.release_function_dict = {"up": [partial(self.key_direction_released, pygame.K_UP)],
                                      "down": [partial(self.key_direction_released, pygame.K_DOWN)],
                                      "right": [partial(self.key_direction_released, pygame.K_RIGHT)],
                                      "left": [partial(self.key_direction_released, pygame.K_LEFT)],
                                      "a": [],
                                      "s": [],
                                      "return": [],
                                      "space": [],
                                      "left ctrl": [],
                                      "left shift": [],
                                      "escape": [],
                                      "tab": [],
                                      "caps lock": []}


    def parse_key_input(self, event_type, key, event):
        if event_type == pygame.KEYDOWN:

            self.gc.add_to_held_key(key)

            if key in [pygame.K_DOWN, pygame.K_UP, pygame.K_RIGHT, pygame.K_LEFT, pygame.K_z]:
                self.key_direction_pressed(key)
            else:
                if pygame.key.name(key) in self.press_function_dict.keys():
                    self.key_pressed(key)

        elif event_type == pygame.KEYUP:
            self.gc.remove_from_held_key(key)

            if key in [pygame.K_DOWN, pygame.K_UP, pygame.K_RIGHT, pygame.K_LEFT, pygame.K_z]:
                self.key_direction_released(key)
            else:
                if pygame.key.name(key) in self.release_function_dict.keys():
                    self.key_released(key)

        elif event_type == pygame.MOUSEBUTTONDOWN:
            self.mouse_clicked(key, event.button)

    def mouse_clicked(self, click, button):
        self.gc.act_on_mouse_click(click, button)

    def key_direction_pressed(self, key):
        self.gc.key_down_queue = key

    def key_pressed(self, key):
        for item in self.press_function_dict[pygame.key.name(key)]:
            item()

    def key_released(self, key):
        for item in self.release_function_dict[pygame.key.name(key)]:
            item()

    def key_rshift_pressed(self):

        rooms = ["Staging_Area", "Farmland", "Marsh", "Mountain"]
        current_room = self.gc.gs.get_current_view_room().room_name
        ind = rooms.index(current_room)
        ind += 1
        if ind == 4:
            ind = 0
        self.gc.view_room(rooms[ind])
        #
        # self.gc.gs.gv.set_camera_to_zero()


    def key_direction_released(self, key):
        if self.gc.key_down_queue == key:
            self.gc.key_down_queue = []


class GhostEyeKeyboardManager(KeyboardManager):
    ID = "GhostEye"

    def __init__(self, gc):
        super().__init__(gc)
        self.gc = gc  # type: GameController
        self.press_function_dict = {"up arrow": [],
                                    "down arrow": [],
                                    "right arrow": [],
                                    "left arrow": [],
                                    "return": [self.gc.clear_key_down_cue, self.gc.gs.produce_player_coords],
                                    "space": [],
                                    "a": [],
                                    "s": [],
                                    "left ctrl": [],
                                    "right ctrl": [],
                                    "left shift": [],
                                    "escape": [],
                                    "tab": [],
                                    "caps lock": [self.gc.close_game]}
        self.release_function_dict = {"a": [],
                                      "s": [self.gc.determine_ghost_eyes_end],
                                      "return": [],
                                      "space": [],
                                      "left ctrl": [],
                                      "left shift": [],
                                      "escape": [],
                                      "tab": [self.gc.end_selected_tool_use],
                                      "caps lock": []}


    def parse_key_input(self, event_type, key, event):
        if event_type == pygame.KEYDOWN:

            self.gc.add_to_held_key(key)

            if key in [pygame.K_DOWN, pygame.K_UP, pygame.K_RIGHT, pygame.K_LEFT, pygame.K_z]:
                self.key_direction_pressed(key)
            else:
                if pygame.key.name(key) in self.press_function_dict.keys():
                    self.key_pressed(key)

        elif event_type == pygame.KEYUP:
            self.gc.remove_from_held_key(key)

            if key in [pygame.K_DOWN, pygame.K_UP, pygame.K_RIGHT, pygame.K_LEFT, pygame.K_z]:
                self.key_direction_released(key)
            else:
                if pygame.key.name(key) in self.release_function_dict.keys():
                    self.key_released(key)

        elif event_type == pygame.MOUSEBUTTONDOWN:
            self.mouse_clicked(key, event.button)

    def mouse_clicked(self, click, button):
        pass

    def key_direction_pressed(self, key):
        self.gc.key_down_queue = key

    def key_pressed(self, key):
        for item in self.press_function_dict[pygame.key.name(key)]:
            item()

    def key_released(self, key):
        for item in self.release_function_dict[pygame.key.name(key)]:
            item()

    def key_direction_released(self, key):
        if self.gc.key_down_queue == key:
            self.gc.key_down_queue = []


class InMenuKeyboardManager(KeyboardManager):
    ID = "InMenu"

    def __init__(self, gc):
        super().__init__(gc)
        self.gc = gc  # type: GameController
        self.press_function_dict = {"up": [self.gc.menu_controller.menu_cursor_up],
                                    "down": [self.gc.menu_controller.menu_cursor_down],
                                    "right": [self.gc.menu_controller.menu_cursor_right],
                                    "left": [self.gc.menu_controller.menu_cursor_left],
                                    "return": [self.gc.menu_controller.menu_choose_option],
                                    "space": [],
                                    "backspace": [self.gc.menu_controller.erase_letter_pressed],
                                    "a": [partial(self.gc.menu_controller.key_letter_pressed, "a")],
                                    "b": [partial(self.gc.menu_controller.key_letter_pressed, "b")],
                                    "c": [partial(self.gc.menu_controller.key_letter_pressed, "c")],
                                    "d": [partial(self.gc.menu_controller.key_letter_pressed, "d")],
                                    "e": [partial(self.gc.menu_controller.key_letter_pressed, "e")],
                                    "f": [partial(self.gc.menu_controller.key_letter_pressed, "f")],
                                    "g": [partial(self.gc.menu_controller.key_letter_pressed, "g")],
                                    "h": [partial(self.gc.menu_controller.key_letter_pressed, "h")],
                                    "i": [partial(self.gc.menu_controller.key_letter_pressed, "i")],
                                    "j": [partial(self.gc.menu_controller.key_letter_pressed, "j")],
                                    "k": [partial(self.gc.menu_controller.key_letter_pressed, "k")],
                                    "l": [partial(self.gc.menu_controller.key_letter_pressed, "l")],
                                    "m": [partial(self.gc.menu_controller.key_letter_pressed, "m")],
                                    "n": [partial(self.gc.menu_controller.key_letter_pressed, "n")],
                                    "o": [partial(self.gc.menu_controller.key_letter_pressed, "o")],
                                    "p": [partial(self.gc.menu_controller.key_letter_pressed, "p")],
                                    "q": [partial(self.gc.menu_controller.key_letter_pressed, "q")],
                                    "r": [partial(self.gc.menu_controller.key_letter_pressed, "r")],
                                    "s": [partial(self.gc.menu_controller.key_letter_pressed, "s")],
                                    "t": [partial(self.gc.menu_controller.key_letter_pressed, "t")],
                                    "u": [partial(self.gc.menu_controller.key_letter_pressed, "u")],
                                    "v": [partial(self.gc.menu_controller.key_letter_pressed, "v")],
                                    "w": [partial(self.gc.menu_controller.key_letter_pressed, "w")],
                                    "x": [partial(self.gc.menu_controller.key_letter_pressed, "x")],
                                    "y": [partial(self.gc.menu_controller.key_letter_pressed, "y")],
                                    "z": [partial(self.gc.menu_controller.key_letter_pressed, "z")],
                                    "left ctrl": [self.gc.menu_controller.exit_all_menus],
                                    "right ctrl": [self.gc.menu_controller.exit_all_menus],
                                    "left shift": [],
                                    "escape": [self.gc.menu_controller.exit_all_menus],
                                    "tab": [],
                                    "caps lock": []}
        self.release_function_dict = {"a": [],
                                      "s": [],
                                      "return": [],
                                      "space": [],
                                      "left ctrl": [],
                                      "left shift": [],
                                      "escape": [],
                                      "tab": [],
                                      "caps lock": []}

    def parse_key_input(self, event_type, key, event):
        if event_type == pygame.KEYDOWN:

            self.gc.add_to_held_key(key)

            if pygame.key.name(key) in self.press_function_dict.keys():
                self.key_pressed(key)

        elif event_type == pygame.KEYUP:
            self.gc.remove_from_held_key(key)

            if key in [pygame.K_DOWN, pygame.K_UP, pygame.K_RIGHT, pygame.K_LEFT, pygame.K_z]:
                self.key_direction_released(key)
            else:
                if pygame.key.name(key) in self.release_function_dict.keys():
                    self.key_released(key)

        elif event_type == pygame.MOUSEBUTTONDOWN:
            self.mouse_clicked(key, event.button)

    def mouse_clicked(self, click, button):
        self.gc.act_on_mouse_click(click, button)

    def key_pressed(self, key):
        for item in self.press_function_dict[pygame.key.name(key)]:
            item()

    def key_released(self, key):
        for item in self.release_function_dict[pygame.key.name(key)]:
            item()


class InTextBoxKeyboardManager(KeyboardManager):
    ID = "InTextBox"

    def __init__(self, gc):
        super().__init__(gc)
        self.gc = gc  # type: GameController
        self.press_function_dict = {"up": [],
                                    "down": [],
                                    "right": [],
                                    "left": [],
                                    "return": [self.gc.menu_controller.text_box_controller.key_return_pressed],
                                    "space": [],
                                    "backspace": [self.gc.menu_controller.text_box_controller.key_backspace_pressed],
                                    "a": [partial(self.gc.menu_controller.text_box_controller.key_letter_pressed, "a")],
                                    "b": [partial(self.gc.menu_controller.text_box_controller.key_letter_pressed, "b")],
                                    "c": [partial(self.gc.menu_controller.text_box_controller.key_letter_pressed, "c")],
                                    "d": [partial(self.gc.menu_controller.text_box_controller.key_letter_pressed, "d")],
                                    "e": [partial(self.gc.menu_controller.text_box_controller.key_letter_pressed, "e")],
                                    "f": [partial(self.gc.menu_controller.text_box_controller.key_letter_pressed, "f")],
                                    "g": [partial(self.gc.menu_controller.text_box_controller.key_letter_pressed, "g")],
                                    "h": [partial(self.gc.menu_controller.text_box_controller.key_letter_pressed, "h")],
                                    "i": [partial(self.gc.menu_controller.text_box_controller.key_letter_pressed, "i")],
                                    "j": [partial(self.gc.menu_controller.text_box_controller.key_letter_pressed, "j")],
                                    "k": [partial(self.gc.menu_controller.text_box_controller.key_letter_pressed, "k")],
                                    "l": [partial(self.gc.menu_controller.text_box_controller.key_letter_pressed, "l")],
                                    "m": [partial(self.gc.menu_controller.text_box_controller.key_letter_pressed, "m")],
                                    "n": [partial(self.gc.menu_controller.text_box_controller.key_letter_pressed, "n")],
                                    "o": [partial(self.gc.menu_controller.text_box_controller.key_letter_pressed, "o")],
                                    "p": [partial(self.gc.menu_controller.text_box_controller.key_letter_pressed, "p")],
                                    "q": [partial(self.gc.menu_controller.text_box_controller.key_letter_pressed, "q")],
                                    "r": [partial(self.gc.menu_controller.text_box_controller.key_letter_pressed, "r")],
                                    "s": [partial(self.gc.menu_controller.text_box_controller.key_letter_pressed, "s")],
                                    "t": [partial(self.gc.menu_controller.text_box_controller.key_letter_pressed, "t")],
                                    "u": [partial(self.gc.menu_controller.text_box_controller.key_letter_pressed, "u")],
                                    "v": [partial(self.gc.menu_controller.text_box_controller.key_letter_pressed, "v")],
                                    "w": [partial(self.gc.menu_controller.text_box_controller.key_letter_pressed, "w")],
                                    "x": [partial(self.gc.menu_controller.text_box_controller.key_letter_pressed, "x")],
                                    "y": [partial(self.gc.menu_controller.text_box_controller.key_letter_pressed, "y")],
                                    "z": [partial(self.gc.menu_controller.text_box_controller.key_letter_pressed, "z")],
                                    "left ctrl": [],
                                    "right ctrl": [self.gc.menu_controller.text_box_controller.key_return_pressed],
                                    "left shift": [],
                                    "escape": [],
                                    "tab": [],
                                    "caps lock": []}
        self.release_function_dict = {"a": [],
                                      "s": [],
                                      "return": [],
                                      "space": [],
                                      "left ctrl": [],
                                      "left shift": [],
                                      "escape": [],
                                      "tab": [],
                                      "caps lock": []}

    def parse_key_input(self, event_type, key, event):
        if event_type == pygame.KEYDOWN:

            self.gc.add_to_held_key(key)

            if pygame.key.name(key) in self.press_function_dict.keys():
                self.key_pressed(key)

        elif event_type == pygame.KEYUP:
            self.gc.remove_from_held_key(key)

            if key in [pygame.K_DOWN, pygame.K_UP, pygame.K_RIGHT, pygame.K_LEFT, pygame.K_z]:
                self.key_direction_released(key)
            else:
                if pygame.key.name(key) in self.release_function_dict.keys():
                    self.key_released(key)

        elif event_type == pygame.MOUSEBUTTONDOWN:
            self.mouse_clicked(key, event.button)

    def mouse_clicked(self, click, button):
        self.gc.menu_controller.text_box_controller.mouse_clicked(click, button)

    def key_pressed(self, key):
        for item in self.press_function_dict[pygame.key.name(key)]:
            item()

    def key_released(self, key):
        for item in self.release_function_dict[pygame.key.name(key)]:
            item()


class InSceneKeyboardManager(KeyboardManager):
    ID = "InScene"

    def __init__(self, gc):
        super().__init__(gc)
        self.gc = gc  # type: GameController
        self.press_function_dict = {"return": [],
                                    "space": [],
                                    "a": [],
                                    "s": [],
                                    "left ctrl": [],
                                    "left shift": [],
                                    "escape": [],
                                    "tab": [],
                                    "caps lock": []}
        self.release_function_dict = {"a": [],
                                      "s": [],
                                      "return": [],
                                      "space": [],
                                      "left ctrl": [],
                                      "left shift": [],
                                      "escape": [],
                                      "tab": [],
                                      "caps lock": []}

    def parse_key_input(self, event_type, key, event):
        if event_type == pygame.KEYDOWN:

            self.gc.add_to_held_key(key)

            if pygame.key.name(key) in self.press_function_dict.keys():
                self.key_pressed(key)

        elif event_type == pygame.KEYUP:
            self.gc.remove_from_held_key(key)

            if pygame.key.name(key) in self.release_function_dict.keys():
                self.key_released(key)

        elif event_type == pygame.MOUSEBUTTONDOWN:
            self.mouse_clicked(key, event.button)

    def mouse_clicked(self, click, button):
        pass

    def key_pressed(self, key):
        for item in self.press_function_dict[pygame.key.name(key)]:
            item()

    def key_released(self, key):
        for item in self.release_function_dict[pygame.key.name(key)]:
            item()


class ScreenLayout(object):
    def __init__(self, gc):
        self.gc = gc  # type: Controller
        self.menu_layouts = []
        self.room_layout = None

    def add_current_menus_to_layout(self):
        self.menu_layouts = self.gc.game.gs.ms.get_current_menu_layouts()
        self.room_layout = copy.copy(self.gc.get_current_room_layout())

    def check_for_menu(self, mouse_x, mouse_y):
        selected_menu = False
        for menu in self.menu_layouts:
            menu_start_x = menu["location_x"]
            menu_end_x = menu_start_x + menu["size_x"]
            menu_start_y = menu["location_y"]
            menu_end_y = menu_start_y + menu["size_y"]

            if menu_start_x <= mouse_x <= menu_end_x:
                if menu_start_y <= mouse_y <= menu_end_y:
                    selected_menu = menu["base"]
                else:
                    pass
            else:
                pass
        return selected_menu

    def check_map(self, mouse_x, mouse_y):
        selected_room = None
        base_locator_x = copy.copy(self.gc.game.gs.gv.base_locator_x) * GameSettings.TILESIZE
        base_locator_y = copy.copy(self.gc.game.gs.gv.base_locator_y) * GameSettings.TILESIZE

        camera = self.gc.game.gs.gv.get_camera_loc()

        room_start_x = base_locator_x - camera[0]

        room_end_x = room_start_x + self.room_layout["room_size_x"]
        room_start_y = base_locator_y - camera[1]
        room_end_y = room_start_y + self.room_layout["room_size_y"]
        if room_start_x <= mouse_x <= room_end_x:
            if room_start_y <= mouse_y <= room_end_y:
                selected_room = self.room_layout["room_name"]
            else:
                pass
        else:
            pass
        return selected_room

    def check_mouse_selection(self, mouse_x, mouse_y, button):
        self.add_current_menus_to_layout()
        selected_menu = self.check_for_menu(mouse_x, mouse_y)
        selected_room = self.check_map(mouse_x, mouse_y)
        selected_button = False

        if selected_menu:
            selected_menu_avatar = self.gc.gs.gv.get_menu_avatar(selected_menu + "_avatar")
            selected_button = self.check_menu_for_button(selected_menu_avatar, mouse_x, mouse_y)

        mouse_tile_tuple = self.determine_mouse_tile((mouse_x, mouse_y))

        results_dict = {"selected_menu": selected_menu,
                        "selected_button": selected_button,
                        "selected_room": selected_room,
                        "mouse_tile_tuple": mouse_tile_tuple,
                        "mouse_side": button}

        game_mode = self.gc.return_game_mode()

        if game_mode == Modes.INGAME:
            self.gc.game.gc.process_mouse_click_results(results_dict)
        elif game_mode == Modes.BUILDER:
            self.gc.game.bc.process_mouse_click_results(results_dict)

    def determine_mouse_tile(self, mouse_click):
        mouse_x = mouse_click[0]
        mouse_y = mouse_click[1]

        base_locator_x = copy.copy(self.gc.gs.gv.base_locator_x)
        base_locator_y = copy.copy(self.gc.gs.gv.base_locator_y)
        camera = self.gc.gs.gv.get_camera_loc()

        tile_x = math.ceil((mouse_x + camera[0])/GameSettings.TILESIZE - base_locator_x)
        tile_y = math.ceil((mouse_y + camera[1])/GameSettings.TILESIZE - base_locator_y)

        return((tile_x, tile_y))

    def check_menu_for_button(self, menu_avatar, mouse_x, mouse_y):
        specific_mouse_x = mouse_x - menu_avatar.menu_display_details["coordinates"][0]
        specific_mouse_y = mouse_y - menu_avatar.menu_display_details["coordinates"][1]
        button_avatar_list = menu_avatar.button_list

        selected_button = False

        for button in button_avatar_list:
            button_start_x = button.x
            button_end_x = button_start_x + button.x_size
            button_start_y = button.y
            button_end_y = button_start_y + button.y_size
            if button_start_x <= specific_mouse_x <= button_end_x:
                if button_start_y <= specific_mouse_y <= button_end_y:
                    selected_button = button.name

        return selected_button
