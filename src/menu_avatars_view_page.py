import copy
import textwrap

import pygame

from definitions import GameSettings, Types, Mundane
from game_view import GameView
from spritesheet import Spritesheet


class DisplayText(object):
    def __init__(self, text):
        self.text = text


class DisplayPicture(object):
    def __init__(self, img):
        self.img = img


class TextDisplay(object):
    def __init__(self, text, x, y):
        self.text = text
        self.x = x
        self.y = y


class ImageDisplay(object):
    def __init__(self, image, x, y):
        self.image = image
        self.x = x
        self.y = y


class BaseMenuAvatar(object):
    NAME = "Base_Menu_Avatar"

    def __init__(self, gc, name):
        self.menu_display_details = {}
        self.gc = gc
        self.x = 0
        self.y = 0
        self.offset_x = 15
        self.offset_y = 15
        self.cursor_offset_x = 5
        self.cursor_offset_y = 0
        self.cursor_at = 0
        self.y_space_size = 15
        self.menu_spread_y = self.y_space_size + GameSettings.FONT_SIZE
        self.menu_spread_x = 0
        self.name = name
        self.overlay_body_x = 0
        self.overlay_body_Y = 0
        self.has_header = False
        self.overlay_header_x = 0
        self.overlay_header_y = 0
        self.header_spacing = 0
        self.base_segment_size = 0
        self.spritesheet_height = 0
        self.spritesheet_width = 0
        self.overlay_image = None
        self.shifts = 0
        self.menu_items_list = []
        self.currently_displayed_items = []
        self.final_menu_text = []
        self.final_menu_images = []

        self.max_display_items = 14
        self.menu_display_details = {"default_width": 100, "default_height": 100, "align_x": "center", "align_y": "center", "coordinates": [0, 0]}
        self.fill_out_menu_info()
        self.button_list = []
        self.cage_group_dict = {}
        self.main_font = pygame.font.Font("assets/fonts/PressStart.ttf", GameSettings.FONT_SIZE)

    def process_text_pass_list(self, text_pass_list, assigned_cage_group_name):
        text_surface_list = []

        for item in text_pass_list:
            text_surface_list.append(item.surface)

        self.assign_list_of_images_to_group_cage(assigned_cage_group_name, text_surface_list)

        cage_group_images = self.return_cage_group_images(assigned_cage_group_name)

        for index, item in enumerate(text_pass_list):
            if item.related_button_name:
                part_change_button_avatar = ButtonAvatar(self.gc, item.related_button_name, cage_group_images[index].x, cage_group_images[index].y, cage_group_images[index].text.get_width(), cage_group_images[index].text.get_height())
                self.add_button_to_list(part_change_button_avatar)

    def return_cage_group_images(self, group_name):
        return self.cage_group_dict[group_name].return_image_list()

    def get_offset_to_center_x(self, component_width):
        offset_x = (self.spritesheet_width - component_width)/2
        return offset_x

    def get_offset_to_center_y(self, component_height):
        offset_y = (self.spritesheet_height - component_height)/2
        return offset_y

    def add_button_to_list(self, button_avatar):
        self.button_list.append(button_avatar)

    def add_image_to_cage_group_cage(self, group_name, image, image_x, image_y):
        self.cage_group_dict[group_name].assign_image_to_cage(image, image_x, image_y)

    def assign_list_of_images_to_group_cage(self, group_name, image_list):
        group = self.cage_group_dict[group_name]
        group.assign_list_of_images_to_cage(image_list)

    def fill_out_menu_info(self):
        self.overlay_body_x = self.menu_display_details["default_width"]
        self.overlay_body_Y = self.menu_display_details["default_height"]

        if self.has_header:
            header_calc = self.set_header_y()
            self.overlay_header_x = header_calc[0]
            self.overlay_header_y = header_calc[1]
            self.header_spacing = header_calc[2]

        self.base_segment_size = self.overlay_body_x * GameSettings.MENUSEGMENTSIZE
        self.spritesheet_height = (self.overlay_body_Y * GameSettings.MENUSEGMENTSIZE) + (self.overlay_header_y * GameSettings.MENUSEGMENTSIZE)
        self.spritesheet_width = self.overlay_body_x * GameSettings.MENUSEGMENTSIZE

        if self.has_header:
            self.overlay_image = self.gc.game_view.build_overlay_image("special_menu" + "_overlay", self.overlay_body_x, self.overlay_body_Y, header=self.has_header)
        else:
            self.overlay_image = self.gc.game_view.build_overlay_image("special_menu" + "_overlay", self.overlay_body_x, self.overlay_body_Y)

        self.set_display_coordinates()

    def set_header_y(self):
        font_size = GameSettings.FONT_SIZE
        segment_size = GameSettings.MENUSEGMENTSIZE
        segment_proportion = font_size/segment_size

        header_number_of_items = 1
        header_items_height = header_number_of_items * segment_proportion
        header_border_height = int(self.offset_y / segment_size) * 2
        header_height = header_items_height + header_border_height
        header_width = copy.copy(self.overlay_body_x)
        header_spacing = header_height * segment_size - 5

        return header_width, header_height, header_spacing

    def add_header_spaces(self, header):
        header_text_length = len(header) * 2
        max_width = self.overlay_body_x
        offset = (self.offset_x / GameSettings.MENUSEGMENTSIZE)
        width_less_offsets = max_width / 2 - offset
        header_spaces = int((width_less_offsets - header_text_length / 2) / 2)
        for space in range(header_spaces):
            header = " " + header
        return header

    def get_cursor_at(self, cursor_at):
        cursor_y = 0
        if cursor_at[1] + 1 < self.max_display_items:
            cursor_y = cursor_at[1]
        else:
            cursor_y = self.max_display_items-1

        cursor_loc_x = (cursor_at[0] * self.menu_spread_x) + self.cursor_offset_x
        cursor_loc_y = (cursor_y * self.menu_spread_y) + self.header_spacing + self.offset_y + self.cursor_offset_y

        return cursor_loc_x, cursor_loc_y

    def set_display_coordinates(self):
        x_instruction = self.menu_display_details["align_x"]
        y_instruction = self.menu_display_details["align_y"]
        x = 0
        y = 0

        if x_instruction == "center":
            x = GameSettings.RESOLUTION[0] / 2 - self.spritesheet_width / 2
        elif x_instruction == "left":
            x = 0 + GameSettings.RESOLUTION[0] / GameSettings.MENUEDGE
        elif x_instruction == "right":
            x = GameSettings.RESOLUTION[0] - self.spritesheet_width - GameSettings.RESOLUTION[0] / GameSettings.MENUEDGE
        else:
            x = x_instruction

        if y_instruction == "center":
            y = GameSettings.RESOLUTION[1] / 2 - self.spritesheet_height / 2
        elif y_instruction == "1/4":
            y = GameSettings.RESOLUTION[1] / 4 - self.spritesheet_height / 4
        elif y_instruction == "top":
            y = 0 + GameSettings.RESOLUTION[1] / GameSettings.MENUEDGE
        elif y_instruction == "3/4":
            y = GameSettings.RESOLUTION[1] / 4 * 3 - self.spritesheet_height / 4 * 3
        elif y_instruction == "bottom":
            y = GameSettings.RESOLUTION[1] - self.spritesheet_height - GameSettings.RESOLUTION[1] / GameSettings.MENUEDGE
        else:
            y = y_instruction

        self.menu_display_details["coordinates"][0] = x
        self.menu_display_details["coordinates"][1] = y

    def return_currently_displayed(self, full_items_list, cursor_at):
        currently_displayed_items = []
        size = len(full_items_list)
        shifts = cursor_at[1] + 1 - self.max_display_items
        if shifts < 0:
            shifts = 0

        if size <= self.max_display_items:
            for item in range(size):
                currently_displayed_items.append(full_items_list[item])
        else:
            for item in range(self.max_display_items):
                currently_displayed_items.append(full_items_list[item + shifts])
        return currently_displayed_items

    def get_menu_text_drawing_instructions(self, menu_info):
        menu_info = menu_info
        text_display_list = menu_info.text_display_list
        header = menu_info.header
        cursor_image = menu_info.cursor_image
        cursor_at = menu_info.cursor_at

        final_menu_text = []

        if header:
            self.add_header_spaces(header)
            final_menu_text.append(TextDisplay(header, self.offset_x, self.offset_y))

        if cursor_image:
            cursor_loc = self.get_cursor_at(cursor_at)
            final_menu_text.append(TextDisplay(cursor_image, cursor_loc[0], cursor_loc[1]))

        currently_visible_items = self.return_currently_displayed(text_display_list, cursor_at)

        for position_y in range(len(currently_visible_items)):
            loc_x = self.menu_spread_x + self.offset_x
            loc_y = (position_y * self.menu_spread_y) + self.offset_y + self.header_spacing
            final_menu_text.append(TextDisplay(text_display_list[position_y], loc_x, loc_y))

        self.final_menu_text = final_menu_text
        return final_menu_text

    def get_menu_image_drawing_instructions(self, menu_info):
        final_menu_images = []
        self.final_menu_images = final_menu_images
        return None


class SubMenuAvatar(BaseMenuAvatar):
    NAME = "sub_menu_avatar"

    def __init__(self, gc, name):
        super().__init__(gc, name)

    def update_for_display(self, information_from_ghost, master_menu_display_details):
        menu_x, menu_y = self.determine_menu_size(information_from_ghost.text_display_list)
        self.menu_display_details["default_width"] = menu_x
        self.menu_display_details["default_height"] = menu_y
        spritesheet_width = menu_x * GameSettings.MENUSEGMENTSIZE
        self.menu_display_details["align_x"] = master_menu_display_details["coordinates"][0] - spritesheet_width - 5
        self.menu_display_details["align_y"] = master_menu_display_details["coordinates"][1]
        self.menu_display_details["coordinates"][0] = master_menu_display_details["coordinates"][0] - spritesheet_width - 5
        self.menu_display_details["coordinates"][1] = master_menu_display_details["coordinates"][1]

        self.fill_out_menu_info()

    def determine_menu_size(self, text_display_list):
        longest = max(text_display_list, key=len)
        count = len(text_display_list)
        x_size = (len(longest) * GameSettings.FONT_SIZE + (self.offset_x * 2))/GameSettings.MENUSEGMENTSIZE
        y_size = ((count * GameSettings.FONT_SIZE) + ((count-1) * self.menu_spread_y) + (self.offset_y))/GameSettings.MENUSEGMENTSIZE
        return x_size, y_size


class ListMenuAvatar(BaseMenuAvatar):
    NAME = "list_menu_avatar"

    def __init__(self, gc, name):
        super().__init__(gc, name)

        self.menu_display_details = {"default_width": 30, "default_height": 53, "align_x": "right", "align_y": "center", "coordinates": [0, 0]}
        self.fill_out_menu_info()

    def get_menu_text_drawing_instructions(self, menu_info):
        menu_info = menu_info
        text_display_list = menu_info.text_display_list
        header = menu_info.header
        cursor_image = menu_info.cursor_image
        cursor_at = menu_info.cursor_at

        final_menu_text = []

        if header:
            self.add_header_spaces(header)
            final_menu_text.append(TextDisplay(header, self.offset_x, self.offset_y))

        if cursor_image:
            cursor_loc = self.get_cursor_at(cursor_at)
            final_menu_text.append(TextDisplay(cursor_image, cursor_loc[0], cursor_loc[1]))

        currently_visible_items = self.return_currently_displayed(text_display_list, cursor_at)

        for position_y in range(len(currently_visible_items)):
            loc_x = self.menu_spread_x + self.offset_x
            loc_y = (position_y * self.menu_spread_y) + self.offset_y + self.header_spacing
            item = currently_visible_items[position_y]
            final_menu_text.append(TextDisplay(item, loc_x, loc_y))

        self.final_menu_text = final_menu_text

        return final_menu_text


class ScrollListMenuAvatar(BaseMenuAvatar):
    NAME = "scroll_list_menu_avatar"

    def __init__(self, gc, name, rows, align_x, align_y, has_header=False):
        super().__init__(gc, name)

        self.menu_display_details = {"default_width": 35, "default_height": self.calculate_list_length(rows), "align_x": align_x, "align_y": align_y, "coordinates": [0, 0]}
        self.num_rows = rows
        self.row_size = 15
        self.row_spacing = 15
        self.num_col = 1
        self.col_spacing = 0
        self.menu_list_starting_y = 15
        self.has_header = has_header
        if has_header:
            self.menu_list_starting_y += 30
        self.fill_out_menu_info()
        self.cage_group_dict = {"items_group": ComponentCageGroup(self.gc, self, "items_group", self.num_col, 140, 0, self.num_rows, self.row_size, self.row_spacing, 25, self.menu_list_starting_y, [], "left"),
                                "cursor_group": ComponentCageGroup(self.gc, self, "cursor_group", self.num_col, 10, 0, self.num_rows, self.row_size, self.row_spacing, 10, self.menu_list_starting_y, [], "left")}
        if has_header:
            self.cage_group_dict["header_group"] = ComponentCageGroup(self.gc, self, "header_group", 1, 140, 0, 1, 15, 0, "center", 15, [], "center")

    def calculate_list_length(self, number_of_rows):
        # Total menu height = ((number of rows * row height) + ((number of rows + 1) * space between rows)) / menu_segment_size
        total_menu_height = (number_of_rows * 15) + ((number_of_rows + 1) * 15)
        number_of_segments = total_menu_height/GameSettings.MENUSEGMENTSIZE
        return number_of_segments

    def get_menu_text_drawing_instructions(self, menu_info):
        menu_info = menu_info

        final_menu_text = []
        for item in menu_info.menu_specific_details_dict.keys():
            if item == "header_pass":
                completed_group = self.take_passes_and_assign_to_group(menu_info.menu_specific_details_dict[item], item)
                final_menu_text = final_menu_text + completed_group
            else:
                clipped_passes = self.clip_or_fluff_passes(menu_info.menu_specific_details_dict[item], menu_info.cursor_at, menu_info.blank_component_pass)
                completed_group = self.take_passes_and_assign_to_group(clipped_passes, item)
                final_menu_text = final_menu_text + completed_group

        self.final_menu_text = final_menu_text

        return final_menu_text

    def take_passes_and_assign_to_group(self, pass_dict, image_pass_name):
        image_pass_related_group_name = Mundane.split_str_upto_first_underscore(image_pass_name) + "_group"

        self.process_text_pass_list(pass_dict, image_pass_related_group_name)
        complete_group = self.return_cage_group_images(image_pass_related_group_name)
        return complete_group

    def clip_or_fluff_passes(self, full_pass_list, cursor_at, blank_component_pass):
        currently_displayed_item_passes = []
        lenght_of_pass_list = len(full_pass_list)

        shifts = cursor_at[1] + 1 - self.num_rows
        if shifts < 0:
            shifts = 0

        if lenght_of_pass_list <= self.num_rows:
            difference = self.num_rows - lenght_of_pass_list
            for x in range(difference):
                full_pass_list.append(blank_component_pass)
            lenght_of_pass_list = len(full_pass_list)

        if lenght_of_pass_list <= self.num_rows:
            for item in range(lenght_of_pass_list):
                currently_displayed_item_passes.append(full_pass_list[item])
        else:
            for item in range(self.num_rows):
                currently_displayed_item_passes.append(full_pass_list[item + shifts])
        return currently_displayed_item_passes


class ClickListMenuAvatar(BaseMenuAvatar):
    NAME = "click_list_menu_avatar"

    def __init__(self, gc, name, columns, rows):
        super().__init__(gc, name)

        self.menu_display_details = {"default_width": 35, "default_height": 53, "align_x": "left", "align_y": "bottom", "coordinates": [0, 0]}
        self.fill_out_menu_info()
        self.cage_group_dict = {"items_group": ComponentCageGroup(self.gc, self, "items_group", columns, 140, 0, rows, 15, 15, "left", 15, [], "left")}

    def get_menu_text_drawing_instructions(self, menu_info):
        menu_info = menu_info

        final_menu_text = []
        for item in menu_info.menu_specific_details_dict.keys():
            completed_group = self.take_passes_and_assign_to_group(menu_info.menu_specific_details_dict[item], item)
            final_menu_text = final_menu_text + completed_group

        self.final_menu_text = final_menu_text

        return final_menu_text

    def take_passes_and_assign_to_group(self, pass_dict, image_pass_name):
        image_pass_related_group_name = Mundane.split_str_upto_first_underscore(image_pass_name) + "_group"

        self.process_text_pass_list(pass_dict, image_pass_related_group_name)
        complete_group = self.return_cage_group_images(image_pass_related_group_name)
        return complete_group


class CheckClickListMenuAvatar(BaseMenuAvatar):
    NAME = "click_list_menu_avatar"

    def __init__(self, gc, name, columns, rows):
        super().__init__(gc, name)

        self.menu_display_details = {"default_width": 40, "default_height": 53, "align_x": "left", "align_y": "bottom", "coordinates": [0, 0]}
        self.fill_out_menu_info()
        self.cage_group_dict = {"items_group": ComponentCageGroup(self.gc, self, "items_group", columns, 140, 0, rows, 15, 15, 45, 15, [], "left"),
                                "checks_group": ComponentCageGroup(self.gc, self, "checks_group", columns, 15, 0, rows, 15, 15, "left", 15, [], "left")}

    def get_menu_text_drawing_instructions(self, menu_info):
        menu_info = menu_info

        final_menu_text = []
        for item in menu_info.menu_specific_details_dict.keys():
            completed_group = self.take_passes_and_assign_to_group(menu_info.menu_specific_details_dict[item], item)
            final_menu_text = final_menu_text + completed_group

        self.final_menu_text = final_menu_text

        return final_menu_text

    def take_passes_and_assign_to_group(self, pass_dict, image_pass_name):
        image_pass_related_group_name = Mundane.split_str_upto_first_underscore(image_pass_name) + "_group"

        self.process_text_pass_list(pass_dict, image_pass_related_group_name)
        complete_group = self.return_cage_group_images(image_pass_related_group_name)
        return complete_group


class ObjectiveBuilderListMenuAvatar(CheckClickListMenuAvatar):
    NAME = "objectives_builder_list_menu_avatar"

    def __init__(self, gc, name, columns, rows):
        super().__init__(gc, name, columns, rows)

        self.menu_display_details = {"default_width": 50, "default_height": 63, "align_x": "left", "align_y": "bottom", "coordinates": [0, 0]}
        self.fill_out_menu_info()
        self.cage_group_dict = {"items_group": ComponentCageGroup(self.gc, self, "items_group", columns, 140, 0, rows, 15, 15, 45, 45, [], "left"),
                                "checks_group": ComponentCageGroup(self.gc, self, "checks_group", columns, 15, 0, rows, 15, 15, "left", 45, [], "left"),
                                "button_group": ComponentCageGroup(self.gc, self, "button_group", 1, 140, 0, 1, 15, 0, "center", 15, [], "center"),
                                "textbox_group": ComponentCageGroup(self.gc, self, "textbox_group", 1, 200, 0, 1, 30, 0, "center", 280, [], "center"),
                                "arrows_group": ComponentCageGroup(self.gc, self, "arrows_group", 2, 15, 145, 1, 15, 0, "center", 15, [], "center")}


class BasketMenuAvatar(BaseMenuAvatar):
    NAME = "basket_menu_avatar"

    def __init__(self, gc, name):
        super().__init__(gc, name)

        self.menu_display_details = {"default_width": 40, "default_height": 18, "align_x": "center", "align_y": "3/4", "coordinates": [0, 0]}
        self.fill_out_menu_info()


class ChattingMenuAvatar(BaseMenuAvatar):
    NAME = "chatting_menu_avatar"

    def __init__(self, gc, name):
        super().__init__(gc, name)
        self.offset_x = 130
        self.offset_y = 20
        self.title_offset_y = 20
        self.image_offset_x = 10
        self.image_offset_y = 10
        self.cursor_offset_x = self.offset_x - 10
        self.cursor_offset_y = self.offset_y + 7

        self.menu_display_details = {"default_width": 70, "default_height": 25, "align_x": "center", "align_y": "3/4", "coordinates": [0, 0]}
        self.fill_out_menu_info()
        self.cage_group_dict = {"words_group": ComponentCageGroup(self.gc, self, "words_group", 1, 200, 0, 4, 10, 15, 130, 20, [], "left"),
                                "cursor_group": ComponentCageGroup(self.gc, self, "cursor_group", 1, 8, 0, 4, 10, 15, 130 - 10, 20, [], "left"),
                                "friendship_group": ComponentCageGroup(self.gc, self, "friendship_group", 1, 80, 0, 1, 10, 0, 130 + 120, 20, [], "left"),
                                "image_group": ComponentCageGroup(self.gc, self, "image_group", 1, 200, 0, 1, 200, 0, self.image_offset_x, self.image_offset_y, [], "left")}

    def get_menu_text_drawing_instructions(self, menu_info):
        menu_info = menu_info

        final_menu_text = []
        for item in menu_info.menu_specific_details_dict.keys():
            completed_group = self.take_passes_and_assign_to_group(menu_info.menu_specific_details_dict[item], item)
            final_menu_text = final_menu_text + completed_group

        self.final_menu_text = final_menu_text

        return final_menu_text

    def take_passes_and_assign_to_group(self, pass_dict, image_pass_name):
        image_pass_related_group_name = Mundane.split_str_upto_first_underscore(image_pass_name) + "_group"

        self.process_text_pass_list(pass_dict, image_pass_related_group_name)
        complete_group = self.return_cage_group_images(image_pass_related_group_name)
        return complete_group

    # def get_menu_text_drawing_instructions(self, menu_info):
    #     menu_info = menu_info
    #     header = menu_info.header
    #     text_display_list = menu_info.text_display_list
    #     cursor_image = menu_info.cursor_image
    #     cursor_at = menu_info.cursor_at
    #     speaker_name = menu_info.menu_specific_details_dict["speaker_name"]
    #     friendship_level = menu_info.menu_specific_details_dict["friendship_level"]
    #     actor_type = menu_info.menu_specific_details_dict["actor_type"]
    #
    #     final_menu_text = []
    #
    #     if header:
    #         self.add_header_spaces(header)
    #         final_menu_text.append(TextDisplay(header, self.offset_x, self.offset_y))
    #
    #     if cursor_image:
    #         cursor_loc = self.get_cursor_at(cursor_at)
    #         final_menu_text.append(TextDisplay(cursor_image, cursor_loc[0], cursor_loc[1]))
    #
    #     currently_visible_items = self.return_currently_displayed(text_display_list, cursor_at)
    #
    #     for position_y in range(len(currently_visible_items)):
    #         loc_x = self.menu_spread_x + self.offset_x
    #         loc_y = ((position_y + 1) * self.menu_spread_y) + self.offset_y + self.header_spacing
    #         item = currently_visible_items[position_y]
    #         final_menu_text.append(TextDisplay(item, loc_x, loc_y))
    #
    #     # name and Friendship
    #     text = speaker_name
    #
    #     if actor_type == Types.FRIEND:
    #         text = speaker_name + " [" + str(friendship_level) + "]"
    #
    #     loc_x = self.menu_spread_x + self.offset_x
    #     loc_y = self.offset_y
    #     text = TextDisplay(text, loc_x, loc_y)
    #     final_menu_text.append(text)
    #
    #     self.final_menu_text = final_menu_text
    #     return final_menu_text

    def get_menu_image_drawing_instructions(self, menu_info):
        # face = menu_info.menu_specific_details_dict["face_image"]
        #
        final_menu_images = []
        #
        # loc_x = self.image_offset_x
        # loc_y = self.image_offset_y
        # image = ImageDisplay(face, loc_x, loc_y)
        # final_menu_images.append(image)
        #
        # self.final_menu_images = final_menu_images
        return final_menu_images


class GalleryMenuAvatar(BaseMenuAvatar):
    NAME = "gallery_menu_avatar"

    def __init__(self, gc, name):
        super().__init__(gc, name)
        self.offset_x = 130
        self.offset_y = 20
        self.title_offset_y = 20
        self.image_offset_x = 10
        self.image_offset_y = 10
        self.cursor_offset_x = self.offset_x - 10
        self.cursor_offset_y = self.offset_y + 7

        self.menu_display_details = {"default_width": 30, "default_height": 20, "align_x": "center", "align_y": "center", "coordinates": [0, 0]}
        self.fill_out_menu_info()

    def get_menu_text_drawing_instructions(self, menu_info):
        menu_info = menu_info
        text_display_list = menu_info.text_display_list
        item_name = menu_info.menu_specific_details_dict["item_name"]

        final_menu_text = []

        # item_names
        name_text = Mundane.center_text_x(self.overlay_body_x, 0, item_name)
        final_menu_text.append(TextDisplay(name_text[0], name_text[1], 75))

        # Header
        header_text = Mundane.center_text_x(self.overlay_body_x, 0, menu_info.menu_specific_details_dict["menu_title"])
        final_menu_text.append(TextDisplay(header_text[0], header_text[1], 10))

        if not menu_info.menu_specific_details_dict["is_first_item"]:
            # left arrow
            text = TextDisplay("<", 10, 45)
            final_menu_text.append(text)

        if not menu_info.menu_specific_details_dict["is_last_item"]:
            # left arrow
            text = TextDisplay(">", 130, 45)
            final_menu_text.append(text)

        self.final_menu_text = final_menu_text

        return final_menu_text

    def get_menu_image_drawing_instructions(self, menu_info):
        item_image = menu_info.menu_specific_details_dict["item_image"]
        final_menu_images = []

        loc_y = 20
        image = ImageDisplay(item_image, Mundane.center_image_x(self.overlay_body_x, 0, item_image), loc_y)
        final_menu_images.append(image)

        self.final_menu_images = final_menu_images
        return final_menu_images


class CoupledListMenuAvatar(BaseMenuAvatar):
    def __init__(self, gc, name):
        super().__init__(gc, name)

        self.menu_display_details = {"default_width": 28, "default_height": 85, "align_x": "right", "align_y": "center", "coordinates": [0, 0]}
        self.symbol = "x"
        self.fill_out_menu_info()



    def get_menu_text_drawing_instructions(self, menu_info):
        menu_info = menu_info
        text_display_list = menu_info.text_display_list
        header = menu_info.header
        cursor_image = menu_info.cursor_image
        cursor_at = menu_info.cursor_at

        final_menu_text = []

        if header:
            self.add_header_spaces(header)
            final_menu_text.append(TextDisplay(header, self.offset_x, self.offset_y))

        if cursor_image:
            cursor_loc = self.get_cursor_at(cursor_at)
            final_menu_text.append(TextDisplay(cursor_image, cursor_loc[0], cursor_loc[1]))

        fixed_text_list = []
        for item in text_display_list:
            item_adjusted = self.combine_item_with_detail(item[0], item[1], 13)
            fixed_text_list.append(item_adjusted)

        currently_visible_items = self.return_currently_displayed(fixed_text_list, cursor_at)

        for position_y in range(len(currently_visible_items)):
            loc_x = self.menu_spread_x + self.offset_x
            loc_y = (position_y * self.menu_spread_y) + self.offset_y + self.header_spacing
            item = currently_visible_items[position_y]
            final_menu_text.append(TextDisplay(item, loc_x, loc_y))

        self.final_menu_text = final_menu_text

        return final_menu_text


class SuppliesMenuAvatar(CoupledListMenuAvatar):
    def __init__(self, gc, name):
        super().__init__(gc, name)

        self.has_header = True
        self.menu_display_details = {"default_width": 33, "default_height": 73, "align_x": "right", "align_y": "center", "coordinates": [0, 0]}
        self.fill_out_menu_info()


class GiftGivingMenuAvatar(CoupledListMenuAvatar):
    def __init__(self, gc, name):
        super().__init__(gc, name)

        self.has_header = True
        self.menu_display_details = {"default_width": 33, "default_height": 73, "align_x": "right", "align_y": "center", "coordinates": [0, 0]}
        self.fill_out_menu_info()


class KeyInventoryMenuAvatar(ListMenuAvatar):
    def __init__(self, gc, name):
        super().__init__(gc, name)

        self.has_header = True
        self.menu_display_details = {"default_width": 33, "default_height": 73, "align_x": "right", "align_y": "center", "coordinates": [0, 0]}
        self.fill_out_menu_info()


class SellerMenuAvatar(CoupledListMenuAvatar):
    def __init__(self, gc, name):
        super().__init__(gc, name)

        self.has_header = True
        self.symbol = "$"
        self.menu_display_details = {"default_width": 33, "default_height": 73, "align_x": "right", "align_y": "center", "coordinates": [0, 0]}
        self.fill_out_menu_info()


class AcquireMenuAvatar(ListMenuAvatar):
    NAME = "acquire_menu_avatar"
    def __init__(self, gc, name):
        super().__init__(gc, name)

        self.has_header = True
        self.menu_display_details = {"default_width": 33, "default_height": 73, "align_x": "right", "align_y": "center", "coordinates": [0, 0]}
        self.fill_out_menu_info()


class TreasuresInventoryMenuAvatar(ListMenuAvatar):
    def __init__(self, gc, name):
        super().__init__(gc, name)

        self.has_header = True
        self.menu_display_details = {"default_width": 33, "default_height": 73, "align_x": "right", "align_y": "center", "coordinates": [0, 0]}
        self.fill_out_menu_info()


class StatMenuAvatar(ListMenuAvatar):
    NAME = "stat_menu_avatar"

    def __init__(self, gc, name):
        super().__init__(gc, name)
        self.menu_display_details = {"default_width": 80, "default_height": 8, "align_x": "center", "align_y": "top", "coordinates": [0, 0]}
        self.fill_out_menu_info()

    def get_menu_text_drawing_instructions(self, menu_info):
        menu_info = menu_info
        text_display_list = menu_info.text_display_list
        header = menu_info.header
        cursor_image = menu_info.cursor_image
        cursor_at = menu_info.cursor_at

        final_menu_text = []

        if header:
            self.add_header_spaces(header)
            final_menu_text.append(TextDisplay(header, self.offset_x, self.offset_y))

        if cursor_image:
            cursor_loc = self.get_cursor_at(cursor_at)
            final_menu_text.append(TextDisplay(cursor_image, cursor_loc[0], cursor_loc[1]))

        currently_visible_items = self.return_currently_displayed(text_display_list, cursor_at)

        last_item_x = 0
        for position_y in range(len(currently_visible_items)):
            length = len(currently_visible_items[position_y]) * GameSettings.FONT_SIZE
            loc_x = last_item_x + 15
            loc_y = self.offset_y + self.header_spacing
            final_menu_text.append(TextDisplay(text_display_list[position_y], loc_x, loc_y))
            last_item_x = loc_x + length

        self.final_menu_text = final_menu_text
        return final_menu_text


class GameModeStatMenuAvatar(ListMenuAvatar):
    NAME = "game_mode_stat_menu_avatar"

    def __init__(self, gc, name):
        super().__init__(gc, name)
        self.menu_display_details = {"default_width": 60, "default_height": 65, "align_x": "left", "align_y": "top", "coordinates": [0, 0]}
        self.fill_out_menu_info()

    def get_menu_text_drawing_instructions(self, menu_info):
        menu_info = menu_info
        text_display_list = menu_info.text_display_list
        header = menu_info.header
        cursor_image = menu_info.cursor_image
        cursor_at = menu_info.cursor_at

        final_menu_text = []

        if header:
            self.add_header_spaces(header)
            final_menu_text.append(TextDisplay(header, self.offset_x, self.offset_y))

        if cursor_image:
            cursor_loc = self.get_cursor_at(cursor_at)
            final_menu_text.append(TextDisplay(cursor_image, cursor_loc[0], cursor_loc[1]))

        currently_visible_items = self.return_currently_displayed(text_display_list, cursor_at)

        y_shift = 15
        initial = 15
        for position_y in range(len(currently_visible_items)):
            length = len(currently_visible_items[position_y]) * GameSettings.FONT_SIZE
            loc_x = 15
            loc_y = self.offset_y + self.header_spacing
            final_menu_text.append(TextDisplay(text_display_list[position_y], loc_x, loc_y + y_shift - copy.copy(initial)))
            y_shift += 20
            initial = 0

        self.final_menu_text = final_menu_text
        return final_menu_text


class GameActionDialogueMenuAvatar(ListMenuAvatar):
    NAME = "game_action_dialogue_menu_avatar"

    def __init__(self, gc, name):
        super().__init__(gc, name)
        self.menu_display_details = {"default_width": 70, "default_height": 23, "align_x": "center", "align_y": "bottom", "coordinates": [0, 0]}
        self.fill_out_menu_info()


class DeveloperMenuAvatar(ListMenuAvatar):
    NAME = "developer_menu_avatar"

    def __init__(self, gc, name):
        super().__init__(gc, name)
        self.menu_display_details = {"default_width": 42, "default_height": 30, "align_x": "right", "align_y": "top", "coordinates": [0, 0]}
        self.fill_out_menu_info()


class GuideMenuAvatar(BaseMenuAvatar):
    NAME = "guide_menu_avatar"

    def __init__(self, gc, name):
        super().__init__(gc, name)

        self.menu_display_details = {"default_width": 70, "default_height": 53, "align_x": "center", "align_y": "center", "coordinates": [0, 0]}
        self.offset_x = 10
        self.bg_offset_x = 7
        self.bg_offset_y = 7
        self.offset_y = 1
        self.menu_spread_y = 25
        self.paper_width = 168
        self.image1_light = Spritesheet("Hornby_map_spritesheet", "assets/spritesheets/map_spritesheets/Guide_Top_Light" + ".png",  168, 252).get_image(0, 0)
        self.image2_light = Spritesheet("Hornby_map_spritesheet", "assets/spritesheets/map_spritesheets/Guide_Bottom_Light" + ".png",  168, 252).get_image(0, 0)
        self.image3_light = Spritesheet("Hornby_map_spritesheet", "assets/spritesheets/map_spritesheets/Guide_Top_Light" + ".png",  168, 252).get_image(0, 0)
        self.image4_light = Spritesheet("Hornby_map_spritesheet", "assets/spritesheets/map_spritesheets/Guide_Bottom_Light" + ".png",  168, 252).get_image(0, 0)

        self.image1_dark = Spritesheet("Hornby_map_spritesheet", "assets/spritesheets/map_spritesheets/Guide_Top_Dark" + ".png", 168, 252).get_image(0, 0)
        self.image2_dark = Spritesheet("Hornby_map_spritesheet", "assets/spritesheets/map_spritesheets/Guide_Bottom_Dark" + ".png", 168, 252).get_image(0, 0)
        self.image3_dark = Spritesheet("Hornby_map_spritesheet", "assets/spritesheets/map_spritesheets/Guide_Top_Dark" + ".png", 168, 252).get_image(0, 0)
        self.image4_dark = Spritesheet("Hornby_map_spritesheet", "assets/spritesheets/map_spritesheets/Guide_Bottom_Dark" + ".png", 168, 252).get_image(0, 0)

        self.fill_out_menu_info()

    def get_menu_text_drawing_instructions(self, menu_info):
        final_menu_text = []

        page_width = self.menu_display_details["default_width"]/2

        # left page top half
        header_name1 = menu_info.text_display_list[0]
        header_text1 = Mundane.center_text_x(page_width, 0, header_name1)
        final_menu_text.append(TextDisplay(header_text1[0], header_text1[1] + self.bg_offset_x, self.offset_y + 25))
        colour = menu_info.text_display_list[1]
        final_menu_text.append(TextDisplay(colour, self.offset_x + self.bg_offset_x, self.offset_y + 25 + self.menu_spread_y * 1))
        size = menu_info.text_display_list[2]
        final_menu_text.append(TextDisplay(size, self.offset_x + self.bg_offset_x, self.offset_y + 25 + self.menu_spread_y * 2))
        call = menu_info.text_display_list[3]
        final_menu_text.append(TextDisplay(call, self.offset_x + self.bg_offset_x, self.offset_y + 25 + self.menu_spread_y * 3))

        # left page bottom half
        text_spread = 4
        description = menu_info.text_display_list[4]
        for line in description:
            final_menu_text.append(TextDisplay(line, self.offset_x + self.bg_offset_x, self.offset_y + 60 + self.menu_spread_y * text_spread))
            text_spread += 1

        # right page top half
        header_name2 = menu_info.text_display_list[5]
        header_text2 = Mundane.center_text_x(page_width, 0, header_name2)
        final_menu_text.append(TextDisplay(header_text2[0], header_text2[1] + self.offset_x + self.paper_width, self.offset_y + 25))

        colour2 = menu_info.text_display_list[6]
        final_menu_text.append(TextDisplay(colour2, self.offset_x + self.bg_offset_x + self.paper_width, self.offset_y + 25 + self.menu_spread_y * 1))
        size2 = menu_info.text_display_list[7]
        final_menu_text.append(TextDisplay(size2, self.offset_x + self.bg_offset_x + self.paper_width, self.offset_y + 25 + self.menu_spread_y * 2))
        call2 = menu_info.text_display_list[8]
        final_menu_text.append(TextDisplay(call2, self.offset_x + self.bg_offset_x + self.paper_width, self.offset_y + 25 + self.menu_spread_y * 3))

        # right page bottom half
        description = menu_info.text_display_list[9]
        text_spread = 4
        for line in description:
            final_menu_text.append(TextDisplay(line, self.offset_x + self.bg_offset_x + self.paper_width, self.offset_y + 60 + self.menu_spread_y * text_spread))
            text_spread += 1

        # blinking arrows
        on_first_page = self.gc.make_flashing_text(menu_info.text_display_list[10])
        final_menu_text.append(TextDisplay(on_first_page, self.offset_x + self.bg_offset_x, self.offset_y + 240))

        on_last_page = self.gc.make_flashing_text(menu_info.text_display_list[11])
        final_menu_text.append(TextDisplay(on_last_page, self.offset_x - self.bg_offset_x + self.paper_width * 2 - 12, self.offset_y + 240))

        # page numbers
        left_page = menu_info.menu_specific_details_dict["page_left"]
        if left_page < 10:
            left_page = "0" + str(left_page)
        else:
            left_page = str(left_page)
        final_menu_text.append(TextDisplay(left_page, 80, self.offset_y + 240))
        right_page = menu_info.menu_specific_details_dict["page_right"]
        if right_page < 10:
            right_page = "0" + str(right_page)
        else:
            right_page = str(right_page)
        final_menu_text.append(TextDisplay(right_page, 260, self.offset_y + 240))

        self.final_menu_text = final_menu_text

        return final_menu_text

    def get_menu_image_drawing_instructions(self, menu_info):
        image_list = menu_info.menu_specific_details_dict["image"]
        final_menu_images = []

        image_1_top = self.image1_dark
        image_1_bottom = self.image2_dark
        image_2_top = self.image3_dark
        image_2_bottom = self.image4_dark

        if image_list[0]:
            image_1_top = self.image1_light
        if image_list[1]:
            image_1_bottom = self.image2_light
        if image_list[2]:
            image_2_top = self.image3_light
        if image_list[2]:
            image_2_bottom = self.image4_light

        image = ImageDisplay(image_1_top, self.bg_offset_x, self.bg_offset_y)
        final_menu_images.append(image)

        image = ImageDisplay(image_1_bottom,  self.bg_offset_x, self.bg_offset_y)
        final_menu_images.append(image)

        image = ImageDisplay(image_2_top, self.bg_offset_x + self.paper_width, self.bg_offset_y)
        final_menu_images.append(image)

        image = ImageDisplay(image_2_bottom, self.bg_offset_x + self.paper_width, self.bg_offset_y)
        final_menu_images.append(image)

        self.final_menu_images = final_menu_images

        return final_menu_images


class NumberSelectionMenuAvatar(SubMenuAvatar):
    NAME = "number_selection_menu_avatar"

    def __init__(self, gc, name):
        super().__init__(gc, name)

        self.menu_display_details = {"default_width": 20, "default_height": 10, "align_x": "right", "align_y": "center", "coordinates": [0, 0]}
        self.offset_x = 0
        self.offset_y = 0
        self.fill_out_menu_info()
        self.cage_group_dict = {"number_group": ComponentCageGroup(self.gc, self, "number_group", 1, 40, 0, 1, 10, 0, "center", "center", [], "left"),
                                "arrow_group": ComponentCageGroup(self.gc, self, "arrow_group", 2, 10, 50, 1, 10, 0, "center", "center", [], "left")}

    def get_menu_text_drawing_instructions(self, menu_info):
        menu_info = menu_info

        final_menu_text = []
        for item in menu_info.menu_specific_details_dict.keys():
            completed_group = self.take_passes_and_assign_to_group(menu_info.menu_specific_details_dict[item], item)
            final_menu_text = final_menu_text + completed_group

        self.final_menu_text = final_menu_text

        return final_menu_text

    def take_passes_and_assign_to_group(self, pass_dict, image_pass_name):
        image_pass_related_group_name = Mundane.split_str_upto_first_underscore(image_pass_name) + "_group"

        self.process_text_pass_list(pass_dict, image_pass_related_group_name)
        complete_group = self.return_cage_group_images(image_pass_related_group_name)
        return complete_group

    def update_for_display(self, information_from_ghost, master_menu_display_details):
        spritesheet_width = self.menu_display_details["default_width"] * GameSettings.MENUSEGMENTSIZE
        self.menu_display_details["align_x"] = master_menu_display_details["coordinates"][0] - spritesheet_width - 5
        self.menu_display_details["align_y"] = master_menu_display_details["coordinates"][1]
        self.menu_display_details["coordinates"][0] = master_menu_display_details["coordinates"][0] - spritesheet_width - 5
        self.menu_display_details["coordinates"][1] = master_menu_display_details["coordinates"][1]

        self.fill_out_menu_info()


class TextInputMenuAvatar(SubMenuAvatar):
    NAME = "text_input_menu_avatar"

    def __init__(self, gc, name):
        super().__init__(gc, name)

        self.menu_display_details = {"default_width": 40, "default_height": 7, "align_x": "right", "align_y": "center", "coordinates": [0, 0]}
        self.offset_x = 0
        self.offset_y = 8
        self.fill_out_menu_info()
        self.cage_group_dict = {"textbox_group": ComponentCageGroup(self.gc, self, "textbox_group", 1, 200, 0, 1, 30, 0, "center", self.offset_y, [], "center")}

    def get_menu_text_drawing_instructions(self, menu_info):
        menu_info = menu_info

        final_menu_text = []
        for item in menu_info.menu_specific_details_dict.keys():
            completed_group = self.take_passes_and_assign_to_group(menu_info.menu_specific_details_dict[item], item)
            final_menu_text = final_menu_text + completed_group

        self.final_menu_text = final_menu_text

        return final_menu_text

    def take_passes_and_assign_to_group(self, pass_dict, image_pass_name):
        image_pass_related_group_name = Mundane.split_str_upto_first_underscore(image_pass_name) + "_group"

        self.process_text_pass_list(pass_dict, image_pass_related_group_name)
        complete_group = self.return_cage_group_images(image_pass_related_group_name)
        return complete_group

    def update_for_display(self, information_from_ghost, master_menu_display_details):
        spritesheet_width = self.menu_display_details["default_width"] * GameSettings.MENUSEGMENTSIZE
        self.menu_display_details["align_x"] = master_menu_display_details["coordinates"][0] - spritesheet_width - 5
        self.menu_display_details["align_y"] = master_menu_display_details["coordinates"][1]
        self.menu_display_details["coordinates"][0] = master_menu_display_details["coordinates"][0] - spritesheet_width - 5
        self.menu_display_details["coordinates"][1] = master_menu_display_details["coordinates"][1]

        self.fill_out_menu_info()


class ImageMenuAvatar(BaseMenuAvatar):
    NAME = "image_menu_avatar"

    def __init__(self, gc, name):
        super().__init__(gc, name)
        self.offset_x = 10
        self.offset_y = 8
        self.menu_display_details = {"default_width": 54, "default_height": 35, "align_x": "center", "align_y": "center", "coordinates": [0, 0]}
        self.fill_out_menu_info()
        self.cage_group_dict = {"image_group": ComponentCageGroup(self.gc, self, "image_group", 1, 256, 0, 1, 160, 0, "center", self.offset_y, [], "center")}

    def get_menu_text_drawing_instructions(self, menu_info):
        menu_info = menu_info

        final_menu_text = []
        for item in menu_info.menu_specific_details_dict.keys():
            completed_group = self.take_passes_and_assign_to_group(menu_info.menu_specific_details_dict[item], item)
            final_menu_text = final_menu_text + completed_group

        self.final_menu_text = final_menu_text

        return final_menu_text

    def take_passes_and_assign_to_group(self, pass_dict, image_pass_name):
        image_pass_related_group_name = Mundane.split_str_upto_first_underscore(image_pass_name) + "_group"

        self.process_text_pass_list(pass_dict, image_pass_related_group_name)
        complete_group = self.return_cage_group_images(image_pass_related_group_name)
        return complete_group


class CharacterAssemblyMenuAvatar(BaseMenuAvatar):
    NAME = "character_assembly_menu_avatar"

    def __init__(self, gc, name):
        super().__init__(gc, name)
        self.offset_x = 130
        self.offset_y = 20
        self.title_offset_y = 20
        self.image_offset_x = 10
        self.image_offset_y = 10
        self.cursor_offset_x = self.offset_x - 10
        self.cursor_offset_y = self.offset_y + 7

        self.menu_display_details = {"default_width": 48, "default_height": 75, "align_x": "center", "align_y": "center", "coordinates": [0, 0]}
        self.fill_out_menu_info()
        self.cage_group_dict = {"parts_group": ComponentCageGroup(self.gc, self, "part_group", 3, 50, 10, 2, 10, 10, "center", 320, [], "center"),
                                "spritesheet_group": ComponentCageGroup(self.gc, self, "spritesheet_group", 4, 32, 0, 4, 48, 0, "center", 20, [], "center"),
                                "arrow_group": ComponentCageGroup(self.gc, self, "arrow_group", 2, 15, 200, 1, 15, 0, "center", 330, [], "center"),
                                "primarycolour_group": ComponentCageGroup(self.gc, self, "primarycolour_group", 15, 12, 3, 2, 12, 3, "center", 250, [], "center"),
                                "secondarycolour_group": ComponentCageGroup(self.gc, self, "secondarycolour_group", 15, 12, 3, 2, 12, 3, "center", 285, [], "center"),
                                "textbox_group": ComponentCageGroup(self.gc, self, "textbox_group", 1, 200, 0, 1, 30, 0, "center", 220, [], "center"),
                                "header_group": ComponentCageGroup(self.gc, self, "header_group", 1, 100, 0, 1, 10, 0, "center", 10, [], "center")}

    def get_menu_text_drawing_instructions(self, menu_info):
        menu_info = menu_info

        final_menu_text = []
        for item in menu_info.menu_specific_details_dict.keys():
            completed_group = self.take_passes_and_assign_to_group(menu_info.menu_specific_details_dict[item], item)
            final_menu_text = final_menu_text + completed_group

        self.final_menu_text = final_menu_text

        return final_menu_text

    def take_passes_and_assign_to_group(self, pass_dict, image_pass_name):
        image_pass_related_group_name = Mundane.split_str_upto_first_underscore(image_pass_name) + "_group"

        self.process_text_pass_list(pass_dict, image_pass_related_group_name)
        complete_group = self.return_cage_group_images(image_pass_related_group_name)
        return complete_group

    def layout_text_in_a_grid(self, column_count, column_size, row_count, row_size, starting_x, starting_y, text_list):
        final_list = []

        column_locations = []
        row_locations = []

        column_spacing = 5
        row_spacing = 5

        for index in range(column_count):
            column_loc = starting_x + (index * column_spacing) + (index * column_size)
            column_locations.append(column_loc)

        for index in range(row_count):
            row_loc = starting_y + (index * row_spacing) + (index * row_size)
            row_locations.append(row_loc)

        counter_c = 0
        counter_r = 0
        for index, item in enumerate(text_list):
            text_surface = self.main_font.render(item, True, (0, 0, 0))
            text_item = TextDisplay(text_surface, column_locations[counter_c], row_locations[counter_r])
            final_list.append(text_item)
            counter_c += 1
            if counter_c == column_count:
                counter_r += 1
                counter_c = 0

        return final_list

    def get_menu_image_drawing_instructions(self, menu_info):
        final_menu_images = []

        # box_1_image = self.text_entry_boxes["assembly_box_1"].make_image()
        # final_menu_images.append(box_1_image)

        self.final_menu_images = final_menu_images
        return final_menu_images


class CharacterSpritesheetViewMenu(BaseMenuAvatar):
    NAME = "character_spritesheet_view_menu_avatar"

    def __init__(self, gc, name):
        super().__init__(gc, name)

        self.menu_display_details = {"default_width": 35, "default_height": 55, "align_x": "center", "align_y": "center", "coordinates": [0, 0]}
        self.fill_out_menu_info()
        self.cage_group_dict = {"name_group": ComponentCageGroup(self.gc, self, "name_group", 1, 100, 0, 1, 20, 0, "center", 15, [], "center"),
                                "spritesheet_group": ComponentCageGroup(self.gc, self, "spritesheet_group", 1, 128, 0, 1, 192, 0, "center", 45, [], "center"),
                                "functions_group": ComponentCageGroup(self.gc, self, "functions_group", 2, 70, 0, 1, 20, 0, "center", 250, [], "center"),
                                "arrows_group": ComponentCageGroup(self.gc, self, "arrows_group", 2, 10, 120, 1, 10, 0, "center", 15, [], "center")}

    def get_menu_text_drawing_instructions(self, menu_info):
        menu_info = menu_info

        final_menu_text = []
        for item in menu_info.menu_specific_details_dict.keys():
            completed_group = self.take_passes_and_assign_to_group(menu_info.menu_specific_details_dict[item], item)
            final_menu_text = final_menu_text + completed_group

        self.final_menu_text = final_menu_text

        return final_menu_text

    def take_passes_and_assign_to_group(self, pass_dict, image_pass_name):
        image_pass_related_group_name = Mundane.split_str_upto_first_underscore(image_pass_name) + "_group"

        self.process_text_pass_list(pass_dict, image_pass_related_group_name)
        complete_group = self.return_cage_group_images(image_pass_related_group_name)
        return complete_group


class SelectedFeatureViewMenuAvatar(BaseMenuAvatar):
    NAME = "selected_feature_view_menu_avatar"

    def __init__(self, gc, name):
        super().__init__(gc, name)

        self.menu_display_details = {"default_width": 60, "default_height": 60, "align_x": "right", "align_y": "top", "coordinates": [0, 0]}
        self.fill_out_menu_info()
        self.cage_group_dict = {"spritesheet_group": ComponentCageGroup(self.gc, self, "spritesheet_group", 1, 128, 0, 1, 192, 0, 30, 50, [], "center", "center"),
                                "functions_group": ComponentCageGroup(self.gc, self, "functions_group", 1, 100, 15, 6, 15, 20, "right", 50, [], "center")}

    def get_menu_text_drawing_instructions(self, menu_info):
        menu_info = menu_info

        final_menu_text = []
        for item in menu_info.menu_specific_details_dict.keys():
            completed_group = self.take_passes_and_assign_to_group(menu_info.menu_specific_details_dict[item], item)
            final_menu_text = final_menu_text + completed_group

        self.final_menu_text = final_menu_text

        return final_menu_text

    def take_passes_and_assign_to_group(self, pass_dict, image_pass_name):
        image_pass_related_group_name = Mundane.split_str_upto_first_underscore(image_pass_name) + "_group"

        self.process_text_pass_list(pass_dict, image_pass_related_group_name)
        complete_group = self.return_cage_group_images(image_pass_related_group_name)
        return complete_group


class SpritesheetChooserMenuAvatar(BaseMenuAvatar):
    NAME = "spritesheet_chooser_menu_avatar"

    def __init__(self, gc, name):
        super().__init__(gc, name)

        self.menu_display_details = {"default_width": 35, "default_height": 55, "align_x": "center", "align_y": "center", "coordinates": [0, 0]}
        self.fill_out_menu_info()
        self.cage_group_dict = {"name_group": ComponentCageGroup(self.gc, self, "name_group", 1, 100, 0, 1, 20, 0, "center", 15, [], "center"),
                                "spritesheet_group": ComponentCageGroup(self.gc, self, "spritesheet_group", 1, 128, 0, 1, 192, 0, "center", 45, [], "center"),
                                "functions_group": ComponentCageGroup(self.gc, self, "functions_group", 2, 70, 0, 1, 20, 0, "center", 250, [], "center"),
                                "arrows_group": ComponentCageGroup(self.gc, self, "arrows_group", 2, 10, 120, 1, 10, 0, "center", 15, [], "center")}

    def get_menu_text_drawing_instructions(self, menu_info):
        menu_info = menu_info

        final_menu_text = []
        for item in menu_info.menu_specific_details_dict.keys():
            completed_group = self.take_passes_and_assign_to_group(menu_info.menu_specific_details_dict[item], item)
            final_menu_text = final_menu_text + completed_group

        self.final_menu_text = final_menu_text

        return final_menu_text

    def take_passes_and_assign_to_group(self, pass_dict, image_pass_name):
        image_pass_related_group_name = Mundane.split_str_upto_first_underscore(image_pass_name) + "_group"

        self.process_text_pass_list(pass_dict, image_pass_related_group_name)
        complete_group = self.return_cage_group_images(image_pass_related_group_name)
        return complete_group

    def update_for_display(self, information_from_ghost, master_menu_display_details):
        # menu_x, menu_y = self.determine_menu_size(information_from_ghost.text_display_list)
        # self.menu_display_details["default_width"] = menu_x
        # self.menu_display_details["default_height"] = menu_y
        # spritesheet_width = menu_x * GameSettings.MENUSEGMENTSIZE
        self.menu_display_details["align_x"] = master_menu_display_details["coordinates"][0] - self.spritesheet_width - 5
        self.menu_display_details["align_y"] = master_menu_display_details["coordinates"][1]
        self.menu_display_details["coordinates"][0] = master_menu_display_details["coordinates"][0] - self.spritesheet_width - 5
        self.menu_display_details["coordinates"][1] = master_menu_display_details["coordinates"][1]


class TextEntryBoxAvatar(object):
    def __init__(self, gv, name, x_image, y_image):
        self.gv = gv   # type: GameView
        self.name = name
        self.selected = False
        self.x_image = x_image
        self.y_image = y_image
        self.box_image = self.build_box_image(34, 4)

    def make_image(self):
        image = ImageDisplay(self.box_image, self.x_image, self.y_image)
        return image

    def make_text(self, current_text):
        text = TextDisplay(current_text, self.x_image + 5, self.y_image + 5)
        return text

    def build_box_image(self, size_x, size_y):
        box = self.gv.build_overlay_image(self.name, size_x, size_y)
        return box


class ButtonAvatar(object):
    def __init__(self, gc, name, x, y, x_size, y_size):
        self.x = x
        self.y = y
        self.x_size = x_size
        self.y_size = y_size
        self.gc = gc
        self.name = name


class ComponentCage(object):
    def __init__(self, menu, name, x_size, y_size):
        self.menu = menu
        self.name = name
        self.selected = False
        self.x_size = x_size
        self.y_size = y_size
        self.cage_image = self.make_image()

    def assign_image_to_cage(self, image):
        # image_width = image.get_width()
        # image_height = image.get_height()
        # if image_width > self.x_size:
        #     if image_height > self.y_size:
        #         image_rect = pygame.Rect(0, 0, self.x_size, self.y_size)
        #         self.cage_image = image.subsurface(image_rect)
        #     else:
        #         image_rect = pygame.Rect(0, 0, self.x_size, image_height)
        #         self.cage_image = image.subsurface(image_rect)
        used_width = self.x_size
        if image.get_width() < self.x_size:
            used_width = image.get_width()

        used_height = self.y_size
        if image.get_height() < self.y_size:
            used_height = image.get_height()

        source_rect = (0, 0, used_width, used_height)
        trimmed_image = pygame.Surface((used_width, used_height), pygame.SRCALPHA)
        trimmed_image.blit(image, (0, 0), source_rect)
        self.cage_image = trimmed_image

    def make_image(self):
        square_surface = pygame.Surface((self.x_size, self.y_size), pygame.SRCALPHA)
        square_surface.fill((99, 99, 99))
        return square_surface


class ComponentCageGroup(object):
    def __init__(self, gc, menu, group_name, column_count, column_size, column_spacing, row_count, row_size, row_spacing, starting_x, starting_y, text_list, align_in_cage_x, align_in_cage_y="center"):
        self.gc = gc
        self.total_height = None
        self.total_width = None
        self.column_spacing = column_spacing
        self.row_spacing = row_spacing
        self.menu = menu
        self.group_name = group_name
        self.text_list = text_list
        self.row_size = row_size
        self.row_count = row_count
        self.column_size = column_size
        self.column_count = column_count
        self.cage_list = self.create_cage_grid()
        self.set_total_group_height_width()
        self.align_in_cage_x = align_in_cage_x
        self.align_in_cage_y = align_in_cage_y
        self.starting_y = self.set_starting_y(starting_y)
        self.starting_x = self.set_starting_x(starting_x)

    def set_starting_x(self, starting_x):
        if starting_x == "center":
            starting_x_loc = self.menu.get_offset_to_center_x(self.total_width)
        elif starting_x == "left":
            starting_x_loc = self.menu.offset_x
        elif starting_x == "right":
            starting_x_loc = self.menu.spritesheet_width - self.total_width - self.menu.offset_x
        else:
            starting_x_loc = starting_x
            self.starting_x_type = "number"
        return starting_x_loc

    def set_starting_y(self, starting_y):
        if starting_y == "center":
            starting_y_loc = self.menu.get_offset_to_center_y(self.total_height)
        elif starting_y == "top":
            starting_y_loc = self.menu.offset_y
        elif starting_y == "bottom":
            starting_y_loc = self.menu.spritesheet_height - self.total_height - self.menu.offset_y
        else:
            starting_y_loc = starting_y
            self.starting_y_type = "number"
        return starting_y_loc

    def set_total_group_height_width(self):
        self.total_width = (self.column_count * self.column_size) + ((self.column_count - 1) * self.column_spacing)
        self.total_height = (self.row_count * self.row_size) + ((self.row_count - 1) * self.row_spacing)

    def return_image_list(self):
        final_image_list = []
        for cage in self.cage_list.keys():
            x_loc = self.starting_x + self.cage_list[cage]["assigned_x"]
            y_loc = self.starting_y + self.cage_list[cage]["assigned_y"]
            item = TextDisplay(self.cage_list[cage]["cage_object"].cage_image, x_loc, y_loc)
            final_image_list.append(item)

        return final_image_list

    def assign_image_to_cage(self, image, image_x, image_y):
        # getting the individual cage object and putting the image inside of it
        cage_object = self.cage_list[(image_x - 1, image_y - 1)]["cage_object"]
        cage_object.assign_image_to_cage(image)

        # getting the relative_x of the relevant cage, using that to determine where to draw the new image and updating the assigned_x (which determines where the image gets drawn)
        rel_x = self.cage_list[(image_x - 1, image_y - 1)]["relative_x"]
        new_assigned_x = rel_x

        rel_y = self.cage_list[(image_x - 1, image_y - 1)]["relative_y"]
        new_assigned_y = rel_y
        if self.align_in_cage_x == "center":
            new_assigned_x = rel_x + self.get_assigned_x_offset(cage_object.cage_image.get_width())
        if self.align_in_cage_y == "center":
            new_assigned_y = rel_y + self.get_assigned_y_offset(cage_object.cage_image.get_height())
        self.cage_list[(image_x - 1, image_y - 1)]["assigned_y"] = new_assigned_y
        self.cage_list[(image_x - 1, image_y - 1)]["assigned_x"] = new_assigned_x

    def get_assigned_x_offset(self, surface_size_x):
        if surface_size_x < self.column_size:
            offset_x = (self.column_size - surface_size_x)/2
        else:
            offset_x = 0

        return offset_x

    def get_assigned_y_offset(self, surface_size_y):
        if surface_size_y < self.row_size:
            offset_y = (self.row_size - surface_size_y)/2
        else:
            offset_y = 0

        return offset_y

    def assign_list_of_images_to_cage(self, image_list):
        counter_c = 0
        counter_r = 0
        for index, item in enumerate(image_list):
            self.assign_image_to_cage(image_list[index], counter_c + 1, counter_r + 1)
            # self.cage_list[(counter_c, counter_r)]["cage_object"].cage_image = image_list[index]

            counter_c += 1
            if counter_c == self.column_count:
                counter_r += 1
                counter_c = 0

    def create_cage_grid(self):
        final_list = {}

        column_locations = []
        row_locations = []

        for index in range(self.column_count):
            column_loc = (index * self.column_spacing) + (index * self.column_size)
            column_locations.append(column_loc)

        for index in range(self.row_count):
            row_loc = (index * self.row_spacing) + (index * self.row_size)
            row_locations.append(row_loc)

        counter_c = 0
        counter_r = 0
        for item in range(self.row_count * self.column_count):
            cage_name = "cage_" + str(counter_c) + "_" + str(counter_r)
            text_item = {"cage_object": ComponentCage(self.gc, cage_name, self.column_size, self.row_size),
                         "relative_x": column_locations[counter_c],
                         "relative_y": row_locations[counter_r],
                         "assigned_x": column_locations[counter_c],
                         "assigned_y": row_locations[counter_r]}
            final_list[(counter_c, counter_r)] = text_item
            counter_c += 1
            if counter_c == self.column_count:
                counter_r += 1
                counter_c = 0

        return final_list