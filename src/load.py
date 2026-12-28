import csv
import os

import pygame

from definitions import Direction, Types, GameSettings, Mundane
from feature_ghost_data_page import PlayerGhost, JayGhost, FeatureTransition

from item_page import *
from input_manager_controller_page import InGameKeyboardManager, InMenuKeyboardManager, InSceneKeyboardManager, GhostEyeKeyboardManager, BuilderKeyboardManager, InTextBoxKeyboardManager
from menu_avatars_view_page import ListMenuAvatar, CoupledListMenuAvatar, SuppliesMenuAvatar
from position_manager_state_page import Door, Consolidated, SpecialRoom
from spritesheet import SheetHolder


def init_game(g):

    pygame.key.set_repeat()
    # g.game_events.initiate_timers()

    if g.gs.new_game:

        new_game_procedures(g.game_controller, g.gs)
    else:
        continue_game_procedures(g.game_controller, g.gs)

    install_all_components(g.game_controller, g.builder_controller, g.gs)
    install_all_data(g.game_controller, g.builder_controller, g.gs)


def new_game_procedures(gc, gs):
    pass


def access_csv(x, y, csv):
    return csv[y][x]


def read_csv(filename):
    map = []
    int_map = []
    with open(os.path.join(filename), mode='r', encoding='utf-8-sig') as data:
        data = csv.reader(data, delimiter=',')
        for row in data:
            map.append(list(row))
    for row in map:
        int_list = [int(i) for i in row]
        int_map.append(int_list)
    return int_map


def continue_game_procedures(gc, gs):
    pass


def install_all_components(gc, bc, gs):

    def install_keyboard_managers(gc, bc, gs):
        gc.game_view.game_data.add_keyboard_manager_data(InGameKeyboardManager.ID, InGameKeyboardManager(gc))
        gc.game_view.game_data.add_keyboard_manager_data(BuilderKeyboardManager.ID, BuilderKeyboardManager(bc))
        gc.game_view.game_data.add_keyboard_manager_data(InMenuKeyboardManager.ID, InMenuKeyboardManager(gc))
        gc.game_view.game_data.add_keyboard_manager_data(InSceneKeyboardManager.ID, InSceneKeyboardManager(gc))
        gc.game_view.game_data.add_keyboard_manager_data(GhostEyeKeyboardManager.ID, GhostEyeKeyboardManager(gc))
        gc.game_view.game_data.add_keyboard_manager_data(InTextBoxKeyboardManager.ID, InTextBoxKeyboardManager(gc))

    def set_initial_keyboard_manager(gc, gs):
        gc.game.set_active_keyboard_manager(InGameKeyboardManager.ID)

    def install_menus(gc, bc, gs):
        for ghost in gs.ms.menu_load_list:
            gs.ms.add_menu_ghost(ghost.NAME, ghost(gc))

        for ghost in gs.ms.builder_menu_load_list:
            gs.ms.add_menu_ghost(ghost.NAME, ghost(bc))

        for menu in gs.ms.menu_ghost_data_list.values():
            avatar_name = menu.BASE + "_avatar"
            gs.gv.add_menu_avatar(avatar_name, menu.AVATAR(gc, avatar_name))

    def initiate_mixer():
        pygame.mixer.init()
        pygame.mixer.music.set_volume(0.1)
        pygame.mixer.music.load("assets/sound_effects/popping_sound.mp3")
        pygame.mixer.music.load("assets/music/flute_song.mp3")
        # pygame.mixer.music.play(-1)

    install_keyboard_managers(gc, bc, gs)
    set_initial_keyboard_manager(gc, gs)
    install_menus(gc, bc, gs)
    initiate_mixer()


def install_all_data(gc, bc, gs):

    def install_rooms(gs):
        load1 = True
        load2 = True
        load3 = True
        load4 = True
        # gs.gd.add_room_data("Test_Room", (Consolidated("Test_Room", 20, 20, 1, 1)))
        gs.gd.add_room_data("Staging_Area", (SpecialRoom("Staging_Area", 7, 9, 1, 1)))

        if load1:
            gs.gd.add_room_data("Marsh", (SpecialRoom("Marsh", 50, 50, 1, 1)))

            if load2:
                gs.gd.add_room_data("Trophy_Room", (SpecialRoom("Trophy_Room", 9, 30, 1, 1)))
                gs.gd.add_room_data("Arboretum_Room", (Consolidated("Arboretum_Room", 9, 30, 1, 1)))
                gs.gd.add_room_data("Habitat_Room", (Consolidated("Habitat_Room", 20, 20, 1, 1)))
                gs.gd.add_room_data("Garage", (SpecialRoom("Garage", 50, 50, 1, 1)))
                gs.gd.add_room_data("Stadium", (SpecialRoom("Stadium", 50, 50, 1, 1)))

            if load3:
                gs.gd.add_room_data("Field", (SpecialRoom("Field", 30, 30, 1, 1)))
                gs.gd.add_room_data("Island", (SpecialRoom("Island", 25, 20, 1, 1)))
                gs.gd.add_room_data("Forest", (SpecialRoom("Forest", 35, 30, 1, 1)))
                gs.gd.add_room_data("Mountain", (SpecialRoom("Mountain", 35, 50, 1, 1)))
                gs.gd.add_room_data("Pasture", (SpecialRoom("Pasture", 30, 45, 1, 1)))
                gs.gd.add_room_data("Farmland", (SpecialRoom("Farmland", 50, 50, 1, 1)))
                gs.gd.add_room_data("Beach", (SpecialRoom("Beach", 50, 50, 1, 1)))
                gs.gd.add_room_data("Cityblock", (SpecialRoom("Cityblock", 50, 40, 1, 1)))

            if load4:
                gs.gd.add_room_data("Laboratory", (SpecialRoom("Laboratory", 20, 20, 1, 1)))
                gs.gd.add_room_data("Basement", (SpecialRoom("Basement", 20, 20, 1, 1)))
                gs.gd.add_room_data("Loft", (SpecialRoom("Loft", 5, 6, 1, 1)))
                gs.gd.add_room_data("Hold", (SpecialRoom("Hold", 7, 11, 1, 1)))
                gs.gd.add_room_data("Kitchen", (SpecialRoom("Kitchen", 8, 6, 1, 1)))

                gs.gd.add_room_data("Well_Room", (SpecialRoom("Well_Room", 13, 30, 1, 1)))
                gs.gd.add_room_data("Skywalk", (SpecialRoom("Skywalk", 13, 30, 1, 1)))
                gs.gd.add_room_data("Nightwalk", (SpecialRoom("Nightwalk", 13, 30, 1, 1)))
                gs.gd.add_room_data("Marsh2", (SpecialRoom("Marsh2", 50, 100, 1, 1)))

                # gs.gd.add_room_data("Cave", (Consolidated("Cave", 20, 20, 1, 1)))
                # gs.gd.add_room_data("My_House", (Consolidated("My_House", 6, 4, 1, 1)))
                # gs.gd.add_room_data("Bird_Room", (Consolidated("Bird_Room", 20, 20, 1, 1)))

                # gs.gd.add_room_data("Aviary_Room", (Consolidated("Aviary_Room", 9, 30, 1, 1)))
                # gs.gd.add_room_data("Mountain_Room", (Consolidated("Mountain_Room", 35, 30, 1, 1)))
                # gs.gd.add_room_data("Entry_Room", (Consolidated("Entry_Room", 7, 9, 1, 1)))
            # gs.gd.add_room_data("Experiment", (SpecialRoom("Experiment", 13, 13, 1, 1)))

    def install_classes(bc):
        bird_class_objects_file_name = "assets/import_data/bird_class_import.csv"
        bc.import_classes_from_csv(bird_class_objects_file_name)

        character_class_objects_file_name = "assets/import_data/character_class_import.csv"
        bc.import_classes_from_csv(character_class_objects_file_name)

        prop_class_objects_file_name = "assets/import_data/prop_class_import.csv"
        bc.import_classes_from_csv(prop_class_objects_file_name)

        deco_class_objects_file_name = "assets/import_data/deco_class_import.csv"
        bc.import_classes_from_csv(deco_class_objects_file_name)

    def install_features(gc, gs):
        object_class = gs.gd.get_feature_class("Brandon")
        spawn_facing = Direction.DOWN
        display_name = "Brandon"
        unique_name = "Brandon"
        feature_ghost_object = object_class(gs, unique_name, display_name, "None", "Staging_Area",
                                            1, 3, spawn_facing, "yes", display_name,
                                            "Sup", "Sup", "Sup",
                                            "Sup", "Sup", "0",
                                            "0", "Sup", "{'Gift':'Milk-1'}", False)
        feature_ghost_object.special_designation = "Player"
        feature_ghost_object.active = True
        feature_ghost_object.spawn_room = "Staging_Area"
        feature_ghost_object.current_room = "Staging_Area"
        feature_ghost_object.transition_dict = {"throw a ball": FeatureTransition(feature_ghost_object.unique_name, "throw a ball", {"location": (1, 1)})}
        gs.add_feature_ghost(unique_name, feature_ghost_object)
        gs.current_player_unique_name = unique_name


        # gs.add_player_ghost(PlayerGhost(gc.game.gs, 1, 3))
        for room_name in gs.gd.room_data_list.keys():

            map_objects_file_name = "assets/rooms/" + room_name + "/" + room_name + "_1_1_Objects.csv"
            if os.path.isfile(map_objects_file_name):
                gc.import_map_objects_from_csv(map_objects_file_name, room_name)

            prop_file_name = "assets/rooms/" + room_name + "/" + room_name + "_" + "prop_import_dict.csv"
            if os.path.isfile(prop_file_name):
                gc.import_characters_from_csv(prop_file_name, "Prop", room_name)

            bird_file_name = "assets/rooms/" + room_name + "/" + room_name + "_" + "bird_import_dict.csv"
            if os.path.isfile(bird_file_name):
                gc.import_characters_from_csv(bird_file_name, "Bird", room_name)

            deco_file_name = "assets/rooms/" + room_name + "/" + room_name + "_" + "deco_import_dict.csv"
            if os.path.isfile(deco_file_name):
                gc.import_characters_from_csv(deco_file_name, "Deco", room_name)

            character_file_name = "assets/rooms/" + room_name + "/" + room_name + "_" + "character_import_dict.csv"
            if os.path.isfile(character_file_name):
                gc.import_characters_from_csv(character_file_name, "Character", room_name)


    def install_doors(gc, gs):
        load = True
        if load:
            gc.position_manager.add_door("Ladder", "Staging_Area", "Marsh", 1, 6, 16, 40)
            gc.position_manager.add_door("Ladder", "Staging_Area", "Marsh", 1, 7, 40, 17)
            gc.position_manager.add_door("Ladder", "Staging_Area", "Field", 1, 9, 10, 29)
            gc.position_manager.add_door("Ladder", "Staging_Area", "Forest", 2, 9, 8, 13)
            gc.position_manager.add_door("Ladder", "Staging_Area", "Laboratory", 3, 9, 10, 19)
            gc.position_manager.add_door("Ladder", "Staging_Area", "Beach", 4, 9, 35, 35)
            gc.position_manager.add_door("Ladder", "Staging_Area", "Farmland", 5, 9, 22, 22)
            gc.position_manager.add_door("Ladder", "Staging_Area", "Mountain", 6, 9, 21, 42)
            gc.position_manager.add_door("Ladder", "Staging_Area", "Mountain", 7, 9, 12, 23)
            gc.position_manager.add_door("Ladder", "Staging_Area", "Island", 7, 6, 17, 11)
            gc.position_manager.add_door("Ladder", "Staging_Area", "Cityblock", 1, 5, 1, 25)

            gc.position_manager.add_door("Passage", "Staging_Area", "Trophy_Room", 5, 2, 5, 30)
            gc.position_manager.add_door("Passage", "Staging_Area", "Arboretum_Room", 3, 2, 5, 30)
            gc.position_manager.add_door("Passage", "Staging_Area", "Habitat_Room", 1, 2, 10, 20)
            gc.position_manager.add_door("Passage", "Staging_Area", "Garage", 7, 2, 25, 51)
            gc.position_manager.add_door("Passage", "Staging_Area", "Stadium", 6, 2, 25, 51)

            gc.position_manager.add_door("Ladder", "Loft", "Laboratory", 1, 6, 12, 19)
            gc.position_manager.add_door("Ladder", "Laboratory", "Basement", 1, 20, 18, 18)
            gc.position_manager.add_door("Ladder", "Basement", "Hold", 3, 5, 4, 10)
            gc.position_manager.add_door("Walk_Down", "Marsh", "Forest", 6, 49, 25, 1)
            gc.position_manager.add_door("Walk_Down", "Marsh", "Forest", 5, 49, 26, 1)
            gc.position_manager.add_door("Walk_Down", "Field", "Marsh", 15, 31, 40, 0)
            gc.position_manager.add_door("Walk_Down", "Field", "Marsh", 16, 31, 41, 0)
            gc.position_manager.add_door("Walk_Right", "Marsh", "Marsh2", 51, 10, 0, 10)
            gc.position_manager.add_door("Walk_Left", "Laboratory", "Kitchen", 0, 10, 9, 6)
            gc.position_manager.add_door("Walk_Right", "Marsh", "Marsh2", 51, 9, 0, 9)
            gc.position_manager.add_door("Passage", "Marsh", "Well_Room", 37, 42, 7, 29)
            gc.position_manager.add_door("Walk_Down", "Skywalk", "Mountain", 7, 31, 19, 0)
            gc.position_manager.add_door("Walk_Down", "Nightwalk", "Mountain", 7, 31, 18, 0)
            gc.position_manager.add_door("Double_back", "Beach", "Beach", 34, 19, 1, 16)
            gc.position_manager.add_door("Double_back", "Forest", "Mountain", 2, 2, 28, 46)



        # gc.position_manager.add_door("Ladder", "Staging_Area", "Test_Room", 2, 6, 13, 16)
        # gc.position_manager.add_door("Ladder", "Staging_Area", "Cave", 4, 6, 8, 10)

        # gc.position_manager.add_door("Passage", "Test_Room", "Cave", 8, 12, 8, 12)
        # gc.position_manager.add_door("Passage", "Test_Room", "Cave", 15, 10, 15, 10)
        # gc.position_manager.add_door("Ladder", "Cave", "Cave", 15, 8, 5, 7)
        # gc.position_manager.add_door("Feature_Passage", "Test_Room", "My_House", 5, 17, 2, 5)
        # gc.position_manager.add_door("Ladder", "Test_Room", "Bird_Room", 8, 10, 4, 4)
        # gc.position_manager.add_door("Ladder", "Staging_Area", "Bird_Room", 6, 6, 15, 15)
        # gc.position_manager.add_door("Double_back", "Bird_Room", "Cave", 4, 8, 8, 5)
        # gc.position_manager.add_door("Double_back", "Bird_Room", "Marsh", 16, 1, 2, 19)

        # gc.position_manager.add_door("Passage", "Staging_Area", "Aviary_Room", 4, 2, 5, 30)

        #
        # gc.position_manager.add_door("Passage", "Staging_Area", "Well_Room", 1, 2, 7, 29)
        # gc.position_manager.add_door("Ladder", "Staging_Area", "Entry_Room", 1, 6, 1, 6)
        #
        # gc.position_manager.add_door("Double_back", "Entry_Room", "Marsh", 5, 2, 22, 17)


        #
        # gc.position_manager.add_door("Ladder", "Staging_Area", "Experiment", 1, 5, 2, 2)

    def install_spritesheets(gc, gs):
        """gets all of the files out of the feature_spritesheets folder and uses them to make a SheetHolder containing a spritesheet for each item, these get stored in GameData"""

        directory_list = [("character_spritesheets", Types.CHARACTER, (32, 48), (4, 4)),
                          ("prop_spritesheets", Types.PROP, (32, 48), (4, 4)),
                          ("bird_spritesheets", Types.BIRD, (32, 64), (1, 4)),
                          ("deco_spritesheets", Types.DECO, (32, 48), (1, 1))]
        for path_name in directory_list:
            full_path = "assets/spritesheets/feature_spritesheets/" + path_name[0] + "/"
            spritesheets_list = Mundane.get_file_names_from_directory(full_path)
            for file_name in spritesheets_list:
                initial_split_string = Mundane.split_str_upto_first_underscore(file_name)
                if "&" in file_name:
                    secondary_split_string = Mundane.split_str_by_ampersand(initial_split_string)
                    name = secondary_split_string[0]
                    frames_x_size = int(secondary_split_string[1])
                    frames_y_size = int(secondary_split_string[2])
                else:
                    name = Mundane.split_str_upto_first_underscore(file_name)
                    frames_x_size = path_name[2][0]
                    frames_y_size = path_name[2][1]
                spritesheet = Spritesheet(name + "_spritesheet", full_path + file_name, frames_x_size, frames_y_size)
                sheet_holder = SheetHolder(name, path_name[1], spritesheet, spritesheet.sheet.get_width()/frames_x_size, spritesheet.sheet.get_height()/frames_y_size)
                gc.game_data.add_sheet_holder(path_name[1], name, sheet_holder)


    def instal_error_sheets(gc, gs):
        full_path = "assets/spritesheets/special_spritesheets/ImageError_spritesheet.png"
        name = "character_error"
        frames_x_size = 32
        frames_y_size = 48

        XImage = pygame.image.load(full_path).convert_alpha()

        full_error_image = pygame.Surface((frames_x_size, frames_y_size))

        for x in range(2):
            for y in range(3):
                full_error_image.blit(XImage, (x*16, y*16))
        spritesheet = Spritesheet(name + "_spritesheet", full_error_image, frames_x_size, frames_y_size)
        sheet_holder = SheetHolder(name, Types.ERROR, spritesheet, spritesheet.sheet.get_width()/frames_x_size, spritesheet.sheet.get_height()/frames_y_size)
        gc.game_data.add_sheet_holder(Types.ERROR, name, sheet_holder)


    def install_player_avatar(gc, gs):
        """Installs the avatar that starts as the player avatar separately, as it has to be given a special designation"""
        related_ghost = gs.get_player_ghost()
        player_avatar = gc.get_avatar_class(related_ghost.feature_type)(related_ghost.species, related_ghost.x, related_ghost.y, related_ghost.unique_name, related_ghost.figure_size_x, related_ghost.figure_size_y, related_ghost.spawn_facing, related_ghost.assigned_sheet_holder)
        player_avatar.special_designation = "Player"
        gs.gv.add_player_avatar(player_avatar)
        pass

    def install_avatar_all(gc, gs):
        """Collects up the information on all the Feature Ghosts which have been installed in GameState and uses them to create matching avatars that are stored in GameView"""
        feature_name_list = gs.get_all_feature_unique_names()
        for feature_item in feature_name_list:
            related_ghost = gc.gs.feature_ghost_list[feature_item]
            if related_ghost.species != "Jay":
                gc.gs.gv.install_feature_avatar(related_ghost)

    def set_camera_position(gc, gs):
        """Sets the in_game camera position to centre around the character that is currently designated as the player"""
        player_ghost = gs.get_player_ghost()
        gs.gv.set_camera(player_ghost.x, player_ghost.y)

    def install_triggers(gc, gs):
        gc.trigger_manager.setup_trigger_list()

    def spawn_first_room(gc, gs):
        gc.position_manager.spawn_all_initial_room_elements(gs.get_room(gs.get_current_game_room().room_name))

    def install_temp_items(gc, gs):
        items_to_install = [Cheese, Milk, Cream, Banana, Apple, Orange, Mike, Spoon, Mouse, Match, Game, Card, Pizza, Meat, Egg]
        q = 1
        for item in items_to_install:
            gs.gd.add_item_data(item.NAME, item(gc))
            gs.acquire_item(item.NAME, q)
            q *= 3

        gc.inventory_manager.compile_list_sell_prices(items_to_install)

    def install_key_items(gc, gs):
        items_to_install = [Hammer, Pickaxe, Shovel, Whistle, Wrench, MermaidCrown, GhostEye, Axe]
        items_to_acquire = [Hammer, Pickaxe, Shovel, Wrench, MermaidCrown, GhostEye, Axe]
        for item in items_to_install:
            gs.gd.add_key_item_data(item.NAME, item(gc))
        for item in items_to_acquire:
            gs.acquire_key_item(item.NAME)

    def install_treasure_items(gc, gs):
        items_to_install = [ArbutusPermit, PinePermit, OakPermit, GreenSeed, BlueSeed, RedSeed, PurpleSeed, OrangeSeed,
                            PinkSeed, YellowSeed, XKey, PhiKey, GammaKey, XiKey, SigmaKey, OmegaKey, HeartKey]
        items_to_acquire = [ArbutusPermit, PinePermit, OakPermit, GreenSeed, BlueSeed, RedSeed, PurpleSeed, OrangeSeed,
                            PinkSeed, PhiKey, HeartKey]
        for item in items_to_install:
            gs.gd.add_treasure_item_data(item.NAME, item(gc))
        for item in items_to_acquire:
            gs.acquire_treasure_item(item.NAME)

    def install_pickaxe_door_entry(gc, gs):
        pickaxe_door_dict = {"Marsh_13_13": ["Cave", 6, 5, "Double_back"],
                                  "Staging_Area_1_2": ["Cave", 9, 12, "Passage"]}
        for item in pickaxe_door_dict:
            gc.gs.add_pickaxe_door_entry(item, pickaxe_door_dict[item])

    def install_bird_pages(gc, gs): #TODO: Keep working on this
        gc.import_pages_from_csv("assets/import_data/pages_import_dict.csv")
        pages_to_install = gc.import_pages_from_csv("assets/import_data/pages_import_dict.csv")
        for page in pages_to_install:
            if page["segment"] == "top":
                gs.gd.add_bird_page_data(page["bird"] + page["segment"], BirdPage(gc, page["bird"], page["segment"], page["colour"], page["size"], page["call"], None))
            elif page["segment"] == "bottom":
                gs.gd.add_bird_page_data(page["bird"] + page["segment"], BirdPage(gc, page["bird"], page["segment"], None, None, None, page["approach"]))

        # for page in gs.gd.bird_page_data_list.keys():
        #     gc.inventory_manager.acquire_page(gs.gd.bird_page_data_list[page].page_name)

    def install_outfits(gc, gs):
        outfits_list = [("lab_coat", "Lab Coat"), ("green_shirt", "Green Shirt"), ("robot", "Robot"), ["red_shirt", "Red Shirt"], ["blue_shirt", "Blue Shirt"], ["yellow_shirt", "Yellow Shirt"], ["ghost_eye", "Ghost Eye"], ["Mermaid", "Mermaid"], ["ninja_shinobi", "Ninja Shinobi"], ["au_naturel", "Au Naturel"]]
        for outfit_pair in outfits_list:
            gc.outfit_manager.add_outfit(outfit_pair[0], outfit_pair[1])
            gc.outfit_manager.acquire_outfit(outfit_pair[0])

    def install_tileset(gc, gs):
        pass

    def install_goals(gc, gs):
        pass

    def add_sounds(gc, gs):
        reference_dict = ["splash", "popping_sound", "rocks_falling", "pickaxe_tap", "triumph"]
        for item in reference_dict:
            sound_object = pygame.mixer.Sound("assets/sound_effects/" + item + ".mp3")
            sound_object.set_volume(.2)
            gs.gd.add_sound_object(item,sound_object)

    def add_sound_references(gc, gs):
        reference_dict = {"balloon_pop": "popping_sound",
                          "mermaid_swim": "splash",
                          "go_through_door": "popping_sound",
                          "pickaxe_fail": "pickaxe_tap",
                          "pickaxe_success": "rocks_falling",
                          "acquire_key_item": "triumph"}
        for item in reference_dict.keys():
            gs.gd.add_sound_reference(item, reference_dict[item])

    install_temp_items(gc, gs)
    install_outfits(gc, gs)
    install_key_items(gc, gs)
    install_treasure_items(gc, gs)
    install_bird_pages(gc, gs)
    install_goals(gc, gs)
    install_classes(bc)
    install_tileset(gc, gs)
    install_spritesheets(gc, gs)
    install_rooms(gs)
    install_features(gc, gs)
    instal_error_sheets(gc, gs)
    install_player_avatar(gc, gs)
    install_avatar_all(gc, gs)
    set_camera_position(gc, gs)
    install_doors(gc, gs)
    install_pickaxe_door_entry(gc, gs)
    install_triggers(gc, gs)
    spawn_first_room(gc, gs)
    add_sounds(gc, gs)
    add_sound_references(gc,gs)




