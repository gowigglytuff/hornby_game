import copy
import os

from animations_page_view_page import IndependentAnimation, BirdDisappearAnimation
from feature_image_handling import FeatureSpritesheet

from graphics import BuiltOverlay
from input_manager_controller_page import *
from feature_avatar_view_page import CharacterAvatar, PropAvatar, DecoAvatar, BirdAvatar, FeatureAvatar
from definitions import GameSettings, Types
from new_animations import UpdownAnimation, LookAroundAnimation, WalkyAnimationy, RunAnimationy, SpeedWalkyAnimationy, SnapPhotoAnimation, HoldAnimation, FourFrameAnimation
from spritesheet import Spritesheet

if TYPE_CHECKING:
    from game_state import GameData, GameState


class OutfitManager(object):
    def __init__(self, gc):
        self.gc = gc
        self.character_frame_x = 32
        self.character_frame_y = 48
        self.outfits_list = {}

    def put_on_outfit(self, outfit_name):
        outgoing_outfit = copy.copy(self.gc.gs.current_outfit)
        self.gc.gs.current_outfit = outfit_name
        self.gc.gs.revert_outfit = outfit_name
        player = self.gc.game_view.get_player_avatar()
        image = self.outfits_list[outfit_name].spritesheet
        player.spritesheet = copy.copy(image)

    def put_on_temporary_outfit(self, outfit_name):
        outgoing_outfit = copy.copy(self.gc.gs.current_outfit)
        self.gc.gs.revert_outfit = outgoing_outfit
        self.gc.gs.current_outfit = outfit_name
        player = self.gc.game_view.get_player_avatar()
        image = self.outfits_list[outfit_name].spritesheet
        player.spritesheet = copy.copy(image)

    def add_outfit(self, file_name, display_name):
        outfit_object = Outfit(self.gc.gs.gv, file_name, display_name, self.character_frame_x, self.character_frame_y)
        self.outfits_list[file_name] = outfit_object

    def get_outfit(self, outfit_name):
        return self.outfits_list[outfit_name]

    def acquire_outfit(self, outfit_name):
        outfit = self.get_outfit(outfit_name)
        outfit.acquired = True

    def get_acquired_outfits(self):
        outfits_list = copy.copy(self.outfits_list)
        acquired_outfits = []
        for outfit in outfits_list.keys():
            if outfits_list[outfit].acquired:
                acquired_outfits.append(outfits_list[outfit])
        final_list = sorted(acquired_outfits, key=lambda x: x.display_name)
        return final_list


class GameView(object):
    def __init__(self, game_data, game_state):
        self.game_data = game_data  # type: GameData
        self.gs = game_state  # type: GameState
        self.animation_manager = AnimationManager(self)
        self.clock = pygame.time.Clock()
        self.resolution = GameSettings.RESOLUTION
        self.screen_rect = pygame.Rect(0, 0, self.resolution[0], self.resolution[1])
        self.FPS = GameSettings.FPS
        self.view_window = ViewWindow(self, GameSettings.RESOLUTION[0], GameSettings.RESOLUTION[1], 400, 400)
        self.show_view_window = False
        self.square_size = [GameSettings.TILESIZE, GameSettings.TILESIZE]

        self.base_locator_x = ((self.resolution[0] - self.square_size[0]) / self.square_size[0]) / 2 + 1
        self.base_locator_y = (((self.resolution[1] - self.square_size[1]) / self.square_size[1]) / 2 + 1) - GameSettings.SCREEN_OFFSET_Y
        self.avatar_classes = {Types.BIRD: BirdAvatar, Types.ACTOR: CharacterAvatar, Types.CHARACTER: CharacterAvatar, Types.SELLER: CharacterAvatar, Types.FRIEND: CharacterAvatar, Types.PROP: PropAvatar, Types.DECO: DecoAvatar}

        self.in_game_camera = [0, 0]
        self.view_camera = [0, 0]
        self.camera = self.in_game_camera
        os.environ['SDL_VIDEO_WINDOW_POS'] = "%d, %d" % (400, 60)
        self.screen = pygame.display.set_mode(self.resolution)
        self.font_file = "assets/fonts/PressStart.ttf"

        self.font_medium = pygame.font.Font(self.font_file, GameSettings.FONT_SIZE)

        self.tile_frame = 0
        self.night_filter = pygame.Surface(pygame.Rect((0, 0, self.resolution[0], self.resolution[1])).size)
        self.sky_change_increments = 6
        self.fully_dark_hours = 4
        self.sky_change_degree = 15

        self.player_avatar = None
        self.menu_avatar_data_list = {}
        self.feature_avatar_list = {}
        self.current_drawable = []
        self.drawables_refreshed = True
        self.text_bubble_image = Spritesheet("text_bubble_spritesheet", "assets/spritesheets/special_spritesheets/text_bubble_spritesheet_small.png", 96, 48).get_image(0, 0)
        self.whisper_font_size = 6
        self.whisper_font = pygame.font.Font(self.font_file, self.whisper_font_size)
        self.shout_font_size = 12
        self.shout_font = pygame.font.Font(self.font_file, self.shout_font_size)
        self.speak_font_size = 8
        self.speak_font = pygame.font.Font(self.font_file, self.speak_font_size)
        self.small_font_size = 6
        self.small_font = pygame.font.Font(self.font_file, self.small_font_size)
        self.show_mouse_hover = False
        self.mouse_hover_location = (640, 546)
        self.previous_mouse_hover_location = (640, 546)
        self.mouse_hover_image = pygame.Surface((32, 32))
        self.set_mouse_hover_to_default()

    def update_mouse_hover(self, active, x, y):
        if active:
            self.show_mouse_hover = True
            self.mouse_hover_location = (x, y)
            if self.check_if_mew_mouse_hover_tile():
                if self.gs.bc.lb.selected_feature:
                    if self.gs.bc.lb.check_if_can_drop_feature(self.gs.get_current_view_room().room_name, self.mouse_hover_location[0], self.mouse_hover_location[1]):
                        self.update_mouse_hover_colour("blue")
                    else:
                        self.update_mouse_hover_colour("red")
                else:
                    self.update_mouse_hover_colour("white")
        else:
            self.show_mouse_hover = False

    def check_if_mew_mouse_hover_tile(self):
        new_tile = False
        current_x_tile = self.mouse_hover_location[0]
        current_y_tile = self.mouse_hover_location[1]
        prev_x_tile = self.previous_mouse_hover_location[0]
        prev_y_tile = self.previous_mouse_hover_location[1]
        if (current_y_tile != prev_y_tile) or (prev_x_tile != current_x_tile):
            new_tile = True
        self.previous_mouse_hover_location = self.mouse_hover_location
        return new_tile

    def set_mouse_hover_image_selected(self, tiles_x, tiles_y):
        self.mouse_hover_image = pygame.Surface((32 * tiles_x, 32 * tiles_y))
        if self.gs.bc.lb.check_if_can_drop_feature(self.gs.get_current_view_room().room_name, self.mouse_hover_location[0], self.mouse_hover_location[1]):
            self.update_mouse_hover_colour("blue")
        else:
            self.update_mouse_hover_colour("red")

    def update_mouse_hover_colour(self, colour):
        RED = (200, 0, 0)
        GREEN = (0, 200, 0)
        WHITE = (255, 255, 255)
        if colour == "blue":
            fill = GREEN
        elif colour == "red":
            fill = RED
        else:
            fill = WHITE
        self.mouse_hover_image.fill(fill)
        self.mouse_hover_image.set_alpha(160)

    def set_mouse_hover_to_default(self):
        self.mouse_hover_image = pygame.Surface((32, 32))
        self.update_mouse_hover_colour("white")

    def switch_active_camera(self, new_camera):
        if new_camera == "in_game":
            self.camera = self.in_game_camera
        elif new_camera == "view":
            self.camera = self.view_camera

    def refresh_drawables(self):
        self.drawables_refreshed = True

    def tick(self):
        self.clock.tick(self.FPS)

    def switch_tile_frame(self):
        ref = self.tile_frame
        if ref == 1:
            self.tile_frame = 2
        elif ref == 0:
            self.tile_frame = 1
        elif ref == 2:
            self.tile_frame = 3
        elif ref == 3:
            self.tile_frame = 0

    def set_text_bubble_spacing(self, avatar, avatar_loc_x, avatar_loc_y, bubble_text, box_image, volume):
        box_width = box_image.get_width()
        bubble_offset_x = (box_width - avatar.character_frame_x) / 2
        bubble_x_loc = avatar_loc_x - bubble_offset_x
        bubble_y_loc = avatar_loc_y - (avatar.character_frame_y / 2)

        font = getattr(self, volume.lower() + "_font")
        font_size = getattr(self, volume.lower() + "_font_size")
        text_colour = (0, 0, 0)
        if volume == "Whisper":
            text_colour = (211, 211, 211)

        text_length = len(bubble_text)
        pixels_of_text = text_length * font_size

        item_text = font.render(bubble_text, True, text_colour)

        text_offset_x = int((box_width / 2) - (pixels_of_text / 2))
        text_offset_y = 9

        text_x_loc = text_offset_x + bubble_x_loc
        text_y_loc = text_offset_y + bubble_y_loc

        return box_image, bubble_x_loc, bubble_y_loc, item_text, text_x_loc, text_y_loc

    def get_character_image(self, feature_avatar, image_x, image_y):
        sheet_holder = self.game_data.get_sheet_holder("character", feature_avatar.sheet_name)
        spritesheet = sheet_holder.spritesheet
        image = spritesheet.get_image(image_x, image_y)
        return image

    def get_bird_image(self, feature_avatar, image_x, image_y):
        sheet_holder = self.game_data.get_sheet_holder("bird", feature_avatar.sheet_name)
        spritesheet = sheet_holder.spritesheet
        image = spritesheet.get_image(image_x, image_y)
        return image

    def get_deco_image(self, feature_avatar, image_x, image_y):
        sheet_holder = self.game_data.get_sheet_holder("deco", feature_avatar.sheet_name)
        spritesheet = sheet_holder.spritesheet
        image = spritesheet.get_image(image_x, image_y)
        return image

    def get_prop_image(self, feature_avatar, image_x, image_y):
        sheet_holder = self.game_data.get_sheet_holder("prop", feature_avatar.sheet_name)
        spritesheet = sheet_holder.spritesheet
        image = spritesheet.get_image(image_x, image_y)
        return image

    def get_character_face_image(self, feature_avatar):
        sheet_holder = self.game_data.get_sheet_holder("character", feature_avatar.sheet_name)
        spritesheet = sheet_holder.spritesheet
        face = spritesheet.get_image(0, 0).subsurface(4, 11, 24, 24)
        face_image = pygame.transform.scale(face, [24 * 4, 24 * 4])
        return face_image

    # region DRAWING FEATURES
    def draw_feature(self, feature_avatar):
        camera_x = -self.camera[0] + self.base_locator_x * GameSettings.TILESIZE
        camera_y = -self.camera[1] + self.base_locator_y * GameSettings.TILESIZE
        feature_loc_x = camera_x + (feature_avatar.image_x - 1) * self.square_size[0] + feature_avatar.image_offset_x
        feature_loc_y = camera_y + (feature_avatar.image_y - 1) * self.square_size[1] - feature_avatar.image_offset_y
        if feature_avatar.feature_subtype == Types.CHARACTER:
            self.screen.blit(self.get_character_image(feature_avatar, feature_avatar.current_image_x, feature_avatar.current_image_y), (feature_loc_x, feature_loc_y))
        elif feature_avatar.feature_subtype == Types.PROP:
            self.screen.blit(self.get_prop_image(feature_avatar, feature_avatar.current_image_x, feature_avatar.current_image_y), (feature_loc_x, feature_loc_y))
        elif feature_avatar.feature_subtype == Types.BIRD:
            self.screen.blit(self.get_bird_image(feature_avatar, feature_avatar.current_image_x, feature_avatar.current_image_y), (feature_loc_x, feature_loc_y))
        elif feature_avatar.feature_subtype == Types.DECO:
            self.screen.blit(self.get_deco_image(feature_avatar, feature_avatar.current_image_x, feature_avatar.current_image_y), (feature_loc_x, feature_loc_y))
        else:
            self.screen.blit(feature_avatar.current_image_selected, (feature_loc_x, feature_loc_y))

        if feature_avatar.feature_type == Types.ACTOR:
            if feature_avatar.showing_bubble:
                bubble_results = self.set_text_bubble_spacing(feature_avatar, feature_loc_x, feature_loc_y,
                                                              feature_avatar.bubble_text, self.text_bubble_image, feature_avatar.bubble_volume)
                self.screen.blit(bubble_results[0], [bubble_results[1], bubble_results[2]])
                self.screen.blit(bubble_results[3], [bubble_results[4], bubble_results[5]])

            if self.gs.gc.game.bc.show_unique_names_on and self.gs.gc.game.mode == "builder":
                bubble_results = self.set_text_bubble_spacing(feature_avatar, feature_loc_x, feature_loc_y,
                                                              feature_avatar.unique_name, self.text_bubble_image, "small")
                self.screen.blit(bubble_results[0], [bubble_results[1], bubble_results[2]])
                self.screen.blit(bubble_results[3], [bubble_results[4], bubble_results[5]])

    def draw_bg(self, current_room):
        pygame.draw.rect(self.screen, (0, 0, 0), self.screen_rect)
        camera_x = -self.camera[0] + self.base_locator_x * GameSettings.TILESIZE
        camera_y = -self.camera[1] + self.base_locator_y * GameSettings.TILESIZE
        room = self.game_data.room_data_list[current_room]
        for plot in room.plot_list.keys():
            selected_plot = room.plot_list[plot]
            plot_location_x = room.plot_size_x * (selected_plot.plot_x - 1) * self.square_size[0]
            plot_location_y = room.plot_size_y * (selected_plot.plot_y - 1) * self.square_size[1]
            self.screen.blit(selected_plot.background_map[self.tile_frame], (camera_x + plot_location_x, camera_y + plot_location_y))

    def draw_mouse_hover(self):
        if self.show_mouse_hover:
            final_image = self.mouse_hover_image
            width = final_image.get_width()
            height = final_image.get_height()
            x_tiles = width/self.square_size[0]
            y_tiles = height / self.square_size[1]
            # self.screen.blit(final_image, [self.mouse_hover_location[0], self.mouse_hover_location[1]])

            camera_x = -self.camera[0] + self.base_locator_x * GameSettings.TILESIZE
            camera_y = -self.camera[1] + self.base_locator_y * GameSettings.TILESIZE
            feature_loc_x = camera_x + (self.mouse_hover_location[0] - 1) * self.square_size[0]
            feature_loc_y = camera_y + (self.mouse_hover_location[1] - 1) * self.square_size[1] - ((y_tiles - 1) * self.square_size[1])
            self.screen.blit(final_image, (feature_loc_x, feature_loc_y))

    def draw_independent_animation(self, animation_ob):
        camera_x = -self.camera[0] + self.base_locator_x * GameSettings.TILESIZE
        camera_y = -self.camera[1] + self.base_locator_y * GameSettings.TILESIZE
        anim_loc_x = camera_x + (animation_ob.image_x - 1) * self.square_size[0] + animation_ob.image_offset_x
        anim_loc_y = camera_y + (animation_ob.image_y - 1) * self.square_size[1] - animation_ob.image_offset_y
        self.screen.blit(animation_ob.spritesheet.get_image(animation_ob.current_image_x, animation_ob.current_image_y), (anim_loc_x, anim_loc_y))

    def draw_all(self, drawables_list, current_room):
        self.draw_bg(current_room)
        self.draw_mouse_hover()

        for drawable in drawables_list:
            if drawable.feature_type == Types.INDANIM:
                self.draw_independent_animation(drawable)
            else:
                self.draw_feature(drawable)

    def set_drawables_list(self, active_ghosts_in_room, active_ind_anims_in_room):
        drawables_list = []

        for feature_ghost in active_ghosts_in_room:
            feature_avatar = self.get_feature_avatar(feature_ghost.unique_name)
            drawables_list.append(feature_avatar)

        for ind_anim in active_ind_anims_in_room:
            drawables_list.append(ind_anim)

        self.current_drawable = drawables_list

    def get_drawables_list(self):
        drawables = copy.copy(self.current_drawable)

        drawing_order = sorted(drawables, key=lambda x: (x.image_y, x.drawing_priority))

        return drawing_order

    # endregion

    # region MENU AVATARS and DRAWING
    def add_menu_avatar(self, menu_avatar_name, menu_avatar_object):
        self.menu_avatar_data_list[menu_avatar_name] = menu_avatar_object

    def get_menu_avatar(self, menu_avatar_name):
        return self.menu_avatar_data_list[menu_avatar_name]

    def get_active_menu_avatar(self):
        active_menu_avatar = self.menu_avatar_data_list[self.gs.ms.menu_stack[0] + "_avatar"]
        return active_menu_avatar

    def build_overlay_image(self, name, x_size, y_size, header=None):
        image = BuiltOverlay(name, x_size, y_size, header=header).build_overlay()
        return image

    def draw_view_window(self):
        if self.show_view_window:
            final_image = self.view_window.image
            self.screen.blit(final_image, [0, 0])

    def draw_special_menu(self, menu_name, menu_info, x, y):
        menu_avatar = self.menu_avatar_data_list[menu_name + "_avatar"]

        final_menu_text = menu_avatar.final_menu_text
        final_menu_images = menu_avatar.final_menu_images

        # compile menu
        final_image = pygame.Surface((menu_avatar.overlay_image.get_width(), menu_avatar.overlay_image.get_height()))
        final_image.blit(menu_avatar.overlay_image, [0, 0])

        if final_menu_images:
            for item in final_menu_images:
                image = item.image
                final_image.blit(image, [item.x, item.y])

        for item in final_menu_text:
            if type(item.text) is str:
                my_font = self.font_medium
                item_text = my_font.render(item.text, True, (0, 0, 0))
                final_image.blit(item_text, [item.x, item.y])
            else:
                final_image.blit(item.text, [item.x, item.y])

        full_menu = final_image

        self.screen.blit(full_menu, (x, y))

    def compile_special_menu(self, text_display_list, image_display_list, overlay):
        final_image = pygame.Surface((overlay.get_width(), overlay.get_height()))
        final_image.blit(overlay, [0, 0])
        for item in text_display_list:
            my_font = pygame.font.Font(self.font_file, GameSettings.FONT_SIZE)
            item_text = my_font.render(item.text, True, (0, 0, 0))
            final_image.blit(item_text, [item.x, item.y])

        if image_display_list:
            for item in image_display_list:
                image = item.image
                final_image.blit(image, [item.x, item.y])

        return final_image

    def set_menu_display_coordinates(self, name):
        name = name + "_avatar"
        menu_avatar = self.menu_avatar_data_list[name]
        x_instruction = menu_avatar.menu_display_details["align_x"]
        y_instruction = menu_avatar.menu_display_details["align_y"]
        x = 0
        y = 0

        if x_instruction == "center":
            x = GameSettings.RESOLUTION[0] / 2 - menu_avatar.spritesheet_width / 2
        elif x_instruction == "left":
            x = 0 + GameSettings.RESOLUTION[0] / GameSettings.MENUEDGE
        elif x_instruction == "right":
            x = GameSettings.RESOLUTION[0] - menu_avatar.spritesheet_width - GameSettings.RESOLUTION[0] / GameSettings.MENUEDGE
        else:
            x = x_instruction

        if y_instruction == "center":
            y = GameSettings.RESOLUTION[1] / 2 - menu_avatar.spritesheet_height / 2
        elif y_instruction == "1/4":
            y = GameSettings.RESOLUTION[1] / 4 - menu_avatar.spritesheet_height / 4
        elif y_instruction == "top":
            y = 0 + GameSettings.RESOLUTION[1] / GameSettings.MENUEDGE
        elif y_instruction == "3/4":
            y = GameSettings.RESOLUTION[1] / 4 * 3 - menu_avatar.spritesheet_height / 4 * 3
        elif y_instruction == "bottom":
            y = GameSettings.RESOLUTION[1] - menu_avatar.spritesheet_height - GameSettings.RESOLUTION[1] / GameSettings.MENUEDGE
        else:
            y = y_instruction

        menu_avatar.menu_display_details["coordinates"][0] = x
        menu_avatar.menu_display_details["coordinates"][1] = y

    # def update_sub_menu_display_details(self, menu_name, master_menu, information_from_ghost):
    #     selected_menu_avatar = self.menu_avatar_data_list[menu_name + "_avatar"]
    #     selected_menu_avatar.fill_out_menu_info(information_from_ghost)
    #     selected_menu_display_details = selected_menu_avatar.menu_display_details
    #
    #     master_menu_avatar = self.menu_avatar_data_list[master_menu + "_avatar"]
    #     master_menu_display_details = master_menu_avatar.menu_display_details
    #
    #     selected_menu_display_details["coordinates"][0] = master_menu_display_details["coordinates"][0] - selected_menu_avatar.spritesheet_width - 5
    #     selected_menu_display_details["coordinates"][1] = master_menu_display_details["coordinates"][1]

    def update_sub_menu_display_details(self, menu_name, master_menu, information_from_ghost):
        selected_sub_menu_avatar = self.get_menu_avatar(menu_name + "_avatar")
        # selected_menu_avatar.fill_out_menu_info(information_from_ghost)
        # selected_menu_display_details = selected_sub_menu_avatar.menu_display_details

        master_menu_avatar = self.menu_avatar_data_list[master_menu + "_avatar"]
        master_menu_display_details = master_menu_avatar.menu_display_details

        selected_sub_menu_avatar.update_for_display(information_from_ghost, master_menu_display_details)

    def update_menu_display_details(self, menu_name, information_from_ghost):
        selected_menu_avatar = self.menu_avatar_data_list[menu_name + "_avatar"]
        selected_menu_avatar.fill_out_menu_info(information_from_ghost)

    # endregion

    # region CAMERA
    def set_camera(self, player_ghost_x, player_ghost_y):
        player_avatar = self.get_player_avatar()
        self.camera[0] = -(player_avatar.image_x - player_ghost_x) * GameSettings.TILESIZE
        self.camera[1] = -(player_avatar.image_y - player_ghost_y) * GameSettings.TILESIZE

    def set_camera_to_zero(self):
        self.camera[0] = 0
        self.camera[1] = 0

    def set_camera_to_coords(self, x, y):
        self.camera[0] = x
        self.camera[1] = y


    def manually_update_camera(self, x_change, y_change):
        self.camera[0] += (x_change * GameSettings.TILESIZE)
        self.camera[1] += (y_change * GameSettings.TILESIZE)

    def get_camera_loc(self):
        return copy.copy(self.camera)

    def slide_camera(self, x_change, y_change):
        self.camera[0] += x_change
        self.camera[1] += y_change

    # endregion

    # region PLAYER AVATAR
    def add_player_avatar(self, player_object):
        self.player_avatar = player_object

    def get_player_avatar(self):
        # return self.player_avatar
        return self.feature_avatar_list[self.gs.current_player_unique_name]

    def update_player_avatar_location(self, player_ghost_x, player_ghost_y):
        self.get_player_avatar().x_image = self.base_locator_x * player_ghost_x
        self.get_player_avatar().y_image = self.base_locator_y * player_ghost_y

    def player_perform_animation(self, name, direction):
        # TODO: THIS IS TEMPORARY FOR TESTING
        animation_name = name

        if direction == Direction.DOWN:
            animation_name = name + "_front"
        elif direction == Direction.UP:
            animation_name = name + "_up"
        elif direction == Direction.LEFT:
            animation_name = name + "_left"
        elif direction == Direction.RIGHT:
            animation_name = name + "_right"
        else:
            animation_name = name

        animation = self.animation_manager.get_animation(animation_name)
        player_avatar = self.get_player_avatar()
        player_avatar.initiate_animation(animation)

    def walk_player_avatar(self, direction):
        animation_direction = "front"
        animation_speed = "walk"

        if direction == Direction.DOWN:
            animation_direction = "front"
        elif direction == Direction.UP:
            animation_direction = "up"
        elif direction == Direction.LEFT:
            animation_direction = "left"
        elif direction == Direction.RIGHT:
            animation_direction = "right"
        if self.gs.gc.running_number == 1:
            animation_speed = "speedwalk"
        elif self.gs.gc.running_number == 0:
            animation_speed = "run"
        animation_name = animation_speed + "_" + animation_direction
        animation = self.animation_manager.get_animation(animation_name)
        player_avatar = self.get_player_avatar()
        player_avatar.initiate_animation(animation)

    # endregion

    # region FEATURE AVATARS

    def get_avatar_class(self, avatar_type):
        return self.avatar_classes[avatar_type]

    def install_feature_avatar(self, related_ghost):
        if related_ghost.feature_subtype == Types.BIRD:
            self.add_feature_avatar(related_ghost.unique_name, self.get_avatar_class(related_ghost.feature_subtype)(related_ghost.species, related_ghost.x, related_ghost.y, related_ghost.unique_name, related_ghost.figure_size_x, related_ghost.figure_size_y, related_ghost.spawn_facing, related_ghost.assigned_sheet_holder))
        elif related_ghost.feature_subtype in [Types.CHARACTER, Types.SELLER, Types.FRIEND]:
            self.add_feature_avatar(related_ghost.unique_name, self.get_avatar_class(related_ghost.feature_type)(related_ghost.species, related_ghost.x, related_ghost.y, related_ghost.unique_name, related_ghost.figure_size_x, related_ghost.figure_size_y, related_ghost.spawn_facing, related_ghost.assigned_sheet_holder))
        elif related_ghost.feature_subtype in [Types.PROP, Types.FEEDER]:
            self.add_feature_avatar(related_ghost.unique_name, self.get_avatar_class(related_ghost.feature_type)(related_ghost.species, related_ghost.x, related_ghost.y, related_ghost.unique_name, related_ghost.figure_size_x, related_ghost.figure_size_y, related_ghost.spawn_facing, related_ghost.assigned_sheet_holder))
        elif related_ghost.feature_subtype in [Types.DECO]:
            self.add_feature_avatar(related_ghost.unique_name, self.get_avatar_class(related_ghost.feature_type)(related_ghost.species, related_ghost.x, related_ghost.y, related_ghost.unique_name, related_ghost.figure_size_x, related_ghost.figure_size_y, related_ghost.spawn_facing, related_ghost.assigned_sheet_holder))
        else:
            self.add_feature_avatar(related_ghost.unique_name, self.get_avatar_class(related_ghost.feature_type)(related_ghost.species, related_ghost.x, related_ghost.y, related_ghost.unique_name, related_ghost.figure_size_x, related_ghost.figure_size_y, related_ghost.spawn_facing))

    def get_feature_avatar(self, name):
        return self.feature_avatar_list[name]

    def add_feature_avatar(self, character_name, character_object):
        self.feature_avatar_list[character_name] = character_object

    def delete_feature_avatar_forever(self, feature_unique_name):
        self.feature_avatar_list.pop(feature_unique_name)

    def change_feature_avatar_facing(self, name, direction):
        self.get_feature_avatar(name).face_feature(direction)

    def walk_feature_avatar(self, name, direction):
        feature_avatar = self.feature_avatar_list[name]
        animation_name = None
        if direction == Direction.DOWN:
            animation_name = "walk_front"
        elif direction == Direction.UP:
            animation_name = "walk_up"
        elif direction == Direction.LEFT:
            animation_name = "walk_left"
        elif direction == Direction.RIGHT:
            animation_name = "walk_right"

        animation_name = animation_name
        animation = self.animation_manager.get_animation(animation_name)
        feature_avatar.initiate_animation(animation)

    def move_avatar_to_chosen_tile(self, chosen_avatar, chosen_tile_x, chosen_tile_y):
        x_change = (chosen_tile_x - chosen_avatar.image_x) * GameSettings.TILESIZE
        y_change = (chosen_tile_y - chosen_avatar.image_y) * GameSettings.TILESIZE
        chosen_avatar.move_avatar(x_change, y_change)

    # endregion

    # region INDEPENDENT ANIMATION
    def get_independent_anim_locations(self):
        anim_location_list = []
        # for anim in self.animation_manager.active_independent_animations.values():
        #     anim_location_list.append([anim, anim.image_y, anim.image_x])
        for anim in self.animation_manager.active_independent_animations.values():
            anim_location_list.append(anim)
        return anim_location_list

    def trigger_independent_animation(self, animation_type, animation_name, bird_unique_name, room, drawing_priority, image_x, image_y, image_offset_x, image_offset_y):
        self.animation_manager.active_independent_animations[animation_name] = (self.animation_manager.independent_animation_name_translator[animation_type](animation_name, bird_unique_name, room, drawing_priority, image_x, image_y, image_offset_x, image_offset_y))

    def complete_independent_animation(self, animation_name):
        self.animation_manager.active_independent_animations.pop(animation_name)
        self.refresh_drawables()

    # endregion


class AnimationManager(object):
    def __init__(self, gv_input):
        self.gv = gv_input  # type:GameView
        self.independent_animation_name_translator = {"bird_disappear_animation": IndependentAnimation, "disappear_animation": BirdDisappearAnimation}
        self.independent_animation_trigger_queue = []
        self.active_independent_animations = {}
        self.animation_dict = {"up_down": UpdownAnimation(Direction.UP),
                               "look_around": LookAroundAnimation(Direction.RIGHT),
                               "walk_front": WalkyAnimationy(Direction.DOWN),
                               "walk_left": WalkyAnimationy(Direction.LEFT),
                               "walk_right": WalkyAnimationy(Direction.RIGHT),
                               "walk_up": WalkyAnimationy(Direction.UP),
                               "snap_photo_down": SnapPhotoAnimation(Direction.DOWN),
                               "snap_photo_left": SnapPhotoAnimation(Direction.LEFT),
                               "snap_photo_right": SnapPhotoAnimation(Direction.RIGHT),
                               "snap_photo_up": SnapPhotoAnimation(Direction.UP),
                               "run_front": RunAnimationy(Direction.DOWN),
                               "run_left": RunAnimationy(Direction.LEFT),
                               "run_right": RunAnimationy(Direction.RIGHT),
                               "run_up": RunAnimationy(Direction.UP),
                               "speedwalk_front": SpeedWalkyAnimationy(Direction.DOWN),
                               "speedwalk_left": SpeedWalkyAnimationy(Direction.LEFT),
                               "speedwalk_right": SpeedWalkyAnimationy(Direction.RIGHT),
                               "speedwalk_up": SpeedWalkyAnimationy(Direction.UP),
                               "hold": HoldAnimation(Direction.UP, 2),
                               "4_frame": FourFrameAnimation(Direction.DOWN)}

    def get_animation(self, name):
        return copy.copy(self.animation_dict[name])

    def add_to_anim_in_progress(self, feature_unique_name):
        self.gv.gs.gc.feature_animations_in_progress.append(feature_unique_name)

    def ask_animator_to_animate(self):
        player_avatar = self.gv.get_player_avatar()
        if self.gv.gs.gc.check_if_player_already_animating():
            self.gv.animation_manager.perform_player_animation(player_avatar)

        for feature_name in self.gv.gs.gc.feature_animations_in_progress:
            feature_ghost = self.gv.gs.get_feature_ghost(feature_name)
            feature_avatar = self.gv.get_feature_avatar(feature_name)

            wrap_up = False
            if self.gv.gs.gc.check_if_feature_already_animating(feature_name):
                wrap_up = self.gv.animation_manager.perform_feature_animation(feature_avatar)
            if wrap_up:
                self.gv.gs.gc.feature_animations_in_progress.remove(feature_name)
                feature_avatar.currently_animating = False
                feature_avatar.current_animation = None
                feature_ghost.currently_animating = False

        # independent animations
        complete_animation_names = []
        for animation_name in self.gv.animation_manager.active_independent_animations.keys():
            animation = self.gv.animation_manager.active_independent_animations[animation_name].animate()
            if animation[4]:
                complete_animation_names.append(animation_name)
        for item in complete_animation_names:
            self.gv.complete_independent_animation(item)

    def add_to_scene_anim_in_progress(self, scene_animation_name):
        self.gv.gs.gc.scene_animations_in_progress.append(scene_animation_name)

    def ask_scene_to_animate(self):
        for scene_animation in self.gv.gs.gc.scene_animations_in_progress:
            if scene_animation.AN_TYPE == "camera":
                wrap_up, follow_up_package = self.gv.animation_manager.perform_scene_animation(scene_animation)
                if wrap_up:
                    self.gv.gs.gc.scene_animations_in_progress.remove(scene_animation)
                    self.gv.gs.gc.scene_manager.waiting_for_animation_to_finish = False
                    self.gv.gs.gc.scene_manager.continue_scene(follow_up_package)

    def perform_player_animation(self, animator):
        animation_result = animator.current_animation.animate()
        if animation_result[2] is not None:
            animator.current_image_x = animation_result[2]
        if animation_result[3] is not None:
            animator.current_image_y = animation_result[3]
        # animator.set_currently_selected_image()
        self.gv.camera[0] += animation_result[0]
        self.gv.camera[1] += animation_result[1]
        player_avatar = self.gv.get_player_avatar()
        player_avatar.image_x += (animation_result[0] / GameSettings.TILESIZE)
        player_avatar.image_y += (animation_result[1] / GameSettings.TILESIZE)
        complete = animation_result[4]
        if complete:
            animator.currently_animating = False
            animator.current_animation = None

    def perform_feature_animation(self, animator):
        wrap_up = False
        animation_result = animator.current_animation.animate()
        if animation_result[2] is not None:
            animator.current_image_x = animation_result[2]
        if animation_result[3] is not None:
            animator.current_image_y = animation_result[3]
        animator.set_currently_selected_image()
        animator.move_avatar(animation_result[0], animation_result[1])
        complete = animation_result[4]
        if complete:
            wrap_up = True
        return wrap_up

    def perform_scene_animation(self, scene_animation):
        wrap_up = False
        animation_result = scene_animation.animate()
        self.gv.slide_camera(animation_result[0], animation_result[1])
        complete = animation_result[2]
        if complete:
            wrap_up = True
        return wrap_up, animation_result[3]


class ViewWindow(object):
    def __init__(self, gv_input, big_x, big_y, little_x, little_y):
        self.gv = gv_input  # type:GameView
        loc_x = (big_x - little_x) / 2
        loc_y = (big_y - little_y) / 2

        COLOR_KEY = (50, 100, 150)  # Magenta (transparent)
        SQUARE_COLOR = (50, 50, 50)  # Blue shape
        FRAME_COLOR = (0, 0, 0)
        frame_size = 12
        inner_frame_size = 6

        punched_square = pygame.Surface((big_x, big_y))
        punched_square.fill(COLOR_KEY)

        pygame.draw.rect(punched_square, SQUARE_COLOR, (0, 0, big_x, big_y))
        pygame.draw.rect(punched_square, FRAME_COLOR, (loc_x - frame_size, loc_y - frame_size, little_x + (frame_size * 2), little_y + (frame_size * 2)))
        pygame.draw.rect(punched_square, SQUARE_COLOR, (loc_x - inner_frame_size, loc_y - inner_frame_size, little_x + (inner_frame_size * 2), little_y + (inner_frame_size * 2)))
        pygame.draw.rect(punched_square, COLOR_KEY, (loc_x, loc_y, little_x, little_y))
        punched_square.set_colorkey(COLOR_KEY)
        self.image = punched_square


class Outfit(object):
    def __init__(self, gv_input, file_name, display_name, character_frame_x, character_frame_y):
        self.gv = gv_input  # type:GameView
        self.character_frame_x = character_frame_x
        self.character_frame_y = character_frame_y
        self.file_name = file_name
        self.display_name = display_name
        self.spritesheet = Spritesheet("player_base_spritesheet", "assets/spritesheets/player_spritesheets/Player_" + self.file_name + "_spritesheet.png", self.character_frame_x, self.character_frame_y)
        self.acquired = False
