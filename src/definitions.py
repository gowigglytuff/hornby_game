import copy
import os
from enum import Enum

import pygame

_ENUM_BASE = 83571983457


class Direction(Enum):
    LEFT = "Left"
    RIGHT = "Right"
    UP = "Up"
    DOWN = "Down"
    ALL = "All"
    MATCH = "Match"
    SWITCH = "Switch"

    @classmethod
    def get_vector_from_direction(cls, direction):
        vector_x = Mundane.direction_feedback(direction, -1, 1, 0, 0)
        vector_y = Mundane.direction_feedback(direction, 0, 0, -1, 1)
        return vector_x, vector_y



class GameSettings(object):
    TILESIZE = 32
    TILESET_IMAGE1 = "assets/tile_set/16x16tileset_frame1.png"
    TILESET_IMAGE2 = "assets/tile_set/16x16tileset_frame2.png"
    TILESET_IMAGE3 = "assets/tile_set/16x16tileset_frame3.png"
    TILESET_IMAGE4 = "assets/tile_set/16x16tileset_frame4.png"
    MENU_STYLE = "assets/spritesheets/menu_spritesheets/menu_structure_gray.png"
    TILESET_SIZE = 40
    # RESOLUTION = (375, 600)
    SCREEN_OFFSET_Y = 0
    RESOLUTION = (312*4, 312*3)
    # RESOLUTION = (850, 850)
    MENUSEGMENTSIZE = 5
    MENUEDGE = 50
    UNIQUEID = 1
    FPS = 60

    FONT_SIZE = 10
    FONT_FILE = "assets/fonts/PressStart.ttf"

    @classmethod
    def get_unique_ID(cls):
        ID = copy.copy(GameSettings.UNIQUEID)
        GameSettings.UNIQUEID += 1
        return ID

# class Modes(Enum):


class Types(object):
    PROP = "Prop"
    CHARACTER = "Character"
    SELLER = "Seller"
    ACTOR = "Actor"
    DECO = "Deco"
    DEFAULT = "Default"
    BASE = "Base"
    SECONDARY = "Secondary"
    STATIC = "Static"
    SUB = "Sub"
    OVERWORLD = "Overworld"
    BIRD = "Bird"
    FRIEND = "Friend"
    TREE = "Tree"
    INDANIM = "independent_animation"
    FEEDER = "Feeder"
    ERROR = "Error"


class Modes(object):
    INGAME = "in_game"
    BUILDER = "builder"

class Functions(object):
    BASKET = "Basket"
    PACKAGE = "Package"
    PAGE = "Page"
    LOCK = "Lock"
    FEEDER = "Feeder"

class Names(Enum):
    BASICMENU = "Basic Menu"


class Mundane(object):

    @classmethod
    def center_text_x(cls, box_width, offset_x, text_to_center):
        offset = (offset_x / GameSettings.MENUSEGMENTSIZE)
        width_less_offsets = box_width / 2 - offset

        text_length = len(text_to_center) * 2
        even_shift = 0
        if len(text_to_center) % 2 == 0:
            even_shift = GameSettings.FONT_SIZE/2

        header_spaces = int((width_less_offsets - text_length / 2) / 2)

        text = text_to_center
        for space in range(header_spaces):
            text = " " + text
        return text, even_shift

    @classmethod
    def center_image_x(cls, box_width, offset_x, surface):
        box_width_less_offsets = (box_width * GameSettings.MENUSEGMENTSIZE) - offset_x

        image_width = surface.get_width()
        x_spacing = (box_width_less_offsets - image_width)/2

        return x_spacing

    @classmethod
    def is_factor(cls, big_number, small_number):
        result = False
        if big_number == 0:
                result = True
        elif big_number != 0:
            if big_number % small_number == 0:
                result = True
        return result

    @classmethod
    def direction_feedback(cls, direction, Left, Right, Up, Down):
        result = Left
        if direction == Direction.UP:
            result = Up

        elif direction == Direction.LEFT:
            result = Left

        elif direction == Direction.DOWN:
            result = Down

        elif direction == Direction.RIGHT:
            result = Right

        return result

    @classmethod
    def get_direction_from_word(cls, word):
        result = None
        if word == "Up":
            result = Direction.UP

        elif word == "Left":
            result = Direction.LEFT

        elif word == "Down":
            result = Direction.DOWN

        elif word == "Right":
            result = Direction.RIGHT
        return result

    @classmethod
    def get_word_from_direction(cls, word):
        result = None
        if word == Direction.UP:
            result = "Up"

        elif word == Direction.LEFT:
            result = "Left"

        elif word == Direction.DOWN:
            result = "Down"

        elif word == Direction.RIGHT:
            result = "Right"
        return result

    @classmethod
    def is_even(cls, number):
        even = False
        if number % 2 == 0:
            even = True
        return even

    @classmethod
    def number_to_string_leading_zeros(cls, number, spaces):
        length = len(str(number))
        string_result = str(number)
        for space in range(spaces-length):
            string_result = "0" + string_result
        return string_result

    @classmethod
    def get_friendship_hearts(cls, friendship):
        friendship_counter = " - - - - "
        if friendship == 0:
            friendship_counter = " - - - - "
        # elif friendship == 1:
        #     friendship_counter = " \u2665 - - - "
        # elif friendship == 2:
        #     friendship_counter = " \u2665 \u2665 - - "
        # elif friendship == 3:
        #     friendship_counter = " \u2665 \u2665 \u2665 - "
        # elif friendship >= 4:
        #     friendship_counter = " \u2665 \u2665 \u2665 \u2665 "
        elif 5 >= friendship >= 1:
            friendship_counter = " \u2665 - - - "
        elif 10 >= friendship >= 6:
            friendship_counter = " \u2665 \u2665 - - "
        elif 15 >= friendship >= 11:
            friendship_counter = " \u2665 \u2665 \u2665 - "
        elif friendship >= 16:
            friendship_counter = " \u2665 \u2665 \u2665 \u2665 "
        return friendship_counter

    @classmethod
    def get_file_names_from_directory(cls, dir_path):
        # Filter to get names of files only
        files = [f for f in os.listdir(dir_path) if os.path.isfile(os.path.join(dir_path, f))]
        return files

    @classmethod
    def change_single_colour_of_surface(cls, surface, colour_to_change, new_colour):
        img_copy = surface.copy()

        primary_part = cls.isolate_part(img_copy, colour_to_change)

        with pygame.PixelArray(primary_part) as pixel_array:
            pixel_array.replace(colour_to_change, new_colour)

        img_copy.blit(primary_part, (0, 0))

        return img_copy

    @classmethod
    def isolate_part(cls, image, colour):
        temp_surface = image.copy()
        mapped_colour = colour
        dummy_colour = (105, 105, 105)

        mapped_integer = temp_surface.map_rgb(mapped_colour)
        dummy_integer = temp_surface.map_rgb(dummy_colour)

        with pygame.PixelArray(temp_surface) as pixel_array:
            for x in range(temp_surface.get_width()):
                for y in range(temp_surface.get_height()):
                    if pixel_array[x, y] != mapped_integer:
                        pixel_array[x, y] = dummy_integer

        temp_surface.set_colorkey(dummy_colour)
        return temp_surface

    @classmethod
    def split_str_upto_first_underscore(cls, text):
        result = text.split('_', 1)[0]
        return result

    @classmethod
    def split_str_by_ampersand(cls, text):
        result = text.split('&')
        return result
