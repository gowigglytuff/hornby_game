import copy
from itertools import chain
from random import choice

import feature_ghost_data_page
from feature_ghost_data_page import PlayerGhost
from menu_ghosts_data_page import StatMenuGhost, SubMenuGhost, SuppliesInventoryMenuGhost, KeyInventoryMenuGhost, ConversationOptionsMenuGhost, GameActionDialogueMenuGhost, ChatMenuGhost, AcquireMenuGhost, GalleryMenuGhost, GiftGivingMenuGhost, TreasureInventoryMenuGhost, GameModeStatMenuGhost, DeveloperMenuGhost, WordsMenuGhost, DepositMenuGhost, CharacterAssemblyMenuGhost, PictureMenuGhost, BasketMenuGhost, SellerOptionsMenuGhost, SellItemMenuGhost, SellerMenuGhost, NumberSelectionMenuGhost, \
    TextInputMenuGhost, BuilderFunctionsMenuGhost, RoomSelectMenuGhost, CharacterSpritesheetViewMenuGhost, ObjectivesCompleterList, SelectedFeatureViewMenuGhost, SpritesheetChooserMenuGhost
from input_manager_controller_page import *
from definitions import Direction, Types, GameSettings, Mundane
from position_manager_state_page import Room, Door
if TYPE_CHECKING:
    from game_controller import GameController


class GameState(object):
    '''
    :type gv: GameView
    :type gc: GameController
    :type gd: GameData
    :type ms: MenuState
    '''
    def __init__(self, game_view, game_data, game_controller, builder_controleer):
        self.gv = game_view
        self.gc = game_controller  # type: GameController
        self.bc = builder_controleer  # type: BuilderController
        self.gd = game_data  # type: GameData
        self.ms = MenuState(self)
        self.cc = ConditionChecker(self) # type:ConditionChecker
        self.ot = ObjectiveTracker(self) # type:ObjectiveTracker
        self.ghost_classes = {}
        self.type_translator = {"Character": Types.CHARACTER, "Seller": Types.SELLER, "Actor": Types.ACTOR, "Prop": Types.PROP, "Deco": Types.DECO}
        self.sub_type_translator = {"None": None, "Character": Types.CHARACTER, "Seller": Types.SELLER,  "Friend": Types.FRIEND, "Bird": Types.BIRD, "Tree": Types.TREE, "Prop": Types.PROP, "Deco": Types.DECO}
        self.direction_translations = {"Up": Direction.UP, "Down": Direction.DOWN, "Left": Direction.LEFT, "Right": Direction.RIGHT}

        self.selected_tool = "Pickaxe"
        self.player_ghost = PlayerGhost(self, 1, 3)  # type: PlayerGhost
        self.current_player_unique_name = None
        self.feature_ghost_list = {}
        # self.deco_ghost_list = {}
        self.current_outfit = "green_shirt"
        self.revert_outfit = "green_shirt"
        self.pickaxe_door_dict = {}

        self.new_game = True
        self.current_view_room = "Staging_Area"
        self.current_game_room = "Staging_Area"
        self.current_room = self.current_game_room
        self.current_player_elevation = 3

        self.your_coins = 127
        self.money_in_pocket = 1000
        self.bird_count = 1
        self.pigeon_count = 5
        self.total_seeds_found = 26
        self.held_pages = []
        self.accessible_terrains = [0]
        self.using_mermaid_crown = False
        self.using_ghost_eye = False
        self.mermaid_crown_initiation = [0,0]
        self.mermaid_crown_counter = 0
        self.mermaid_crown_limit = 20

        self.ghost_eye_initiation = [0,0]
        self.ghost_eye_initiation_facing = None
        self.ghost_eye_counter = 0
        self.ghost_eye_limit = 20
        self.ghost_eye_husk_name = None

        self.day_of_summer = 12
        self.hour_of_day = 1
        self.minute_of_hour = 0
        self.night_filter_current_alpha = 0
        self.current_inventory_dictionary = {}
        self.current_key_inventory_dictionary = {}
        self.current_treasure_inventory_dictionary = {}
        self.current_animations_to_execute = []

        self.action_queue = {}
        self.recently_completed_actions = []
        self.trigger_list = {}




    def check_if_actor_busy(self):
        result = False
        return result

    def add_to_action_queue(self, item_name, item_action_object):
        self.action_queue[item_name] = item_action_object

    def remove_from_action_queue(self, item_name):
        item = self.action_queue.pop(item_name)
        item.reset()

    def spend_money(self, amount):
        self.money_in_pocket -= amount

    def gain_money(self, amount):
        self.money_in_pocket += amount

    def check_if_have_enough_money(self, cost):
        success = False
        if self.money_in_pocket >= cost:
            success = True
        return success

    # def act_on_action_queue(self):
    #     remove_list = []
    #     for actor_ghost_name in self.action_queue.keys():
    #         actor_ghost = self.get_feature_ghost(actor_ghost_name)
    #         is_busy = actor_ghost.check_if_busy()
    #         if not is_busy:
    #             action_object = self.action_queue[actor_ghost_name]
    #             actor_ghost = self.get_feature_ghost(actor_ghost_name)
    #             current_room = self.get_room(actor_ghost.spawn_room)
    #             current_move = action_object.movement_list[action_object.current_action]
    #             direction = None
    #             if current_move[0] == -1:
    #                 direction = Direction.LEFT
    #                 action_type = "movement"
    #             elif current_move[0] == 1:
    #                 direction = Direction.RIGHT
    #                 action_type = "movement"
    #             elif current_move[1] == -1:
    #                 direction = Direction.UP
    #                 action_type = "movement"
    #             elif current_move[1] == 1:
    #                 direction = Direction.DOWN
    #                 action_type = "movement"
    #             else:
    #                 action_type = "stationary"
    #             can_move = True
    #             if action_type == "movement":
    #                 can_move = self.gc.position_manager.check_if_feature_can_move(actor_ghost, direction, current_room)
    #             if can_move:
    #                 self.execute_action_step(actor_ghost_name, action_object)
    #                 if action_object.check_if_complete():
    #                     action_object.reset()
    #                     remove_list.append(actor_ghost_name)
    #     for actor_ghost_name in remove_list:
    #             self.action_queue.pop(actor_ghost_name)

    def act_on_action_queue(self):
        player_name = self.get_player_ghost().unique_name
        remove_list = []
        for actor_ghost_name in self.action_queue.keys():
            if actor_ghost_name == player_name:
                player_ghost = self.get_player_ghost()
                # is_busy = actor_ghost.check_if_busy()
                action_object = self.action_queue[actor_ghost_name]

                complete = action_object.check_if_complete()
                if complete:
                    if not action_object.waiting_on_animation:
                        action_object.reset()
                        remove_list.append(actor_ghost_name)
                else:
                    current_room = self.get_current_game_room()
                    current_move = action_object.sequence[action_object.current_action][1]

                    action_type = current_move[0]
                    direction = current_move[1]

                    can_act = True
                    if action_type == "move":
                        can_act = self.gc.position_manager.check_if_feature_can_move(player_ghost, direction, current_room)
                        if can_act:
                            self.execute_action_step(actor_ghost_name, action_object)
                        else:
                            self.change_feature_facing(actor_ghost_name, direction)

                    if action_type == "slide":
                        self.execute_action_step(actor_ghost_name, action_object)


            else:
                actor_ghost = self.get_feature_ghost(actor_ghost_name)
                is_busy = actor_ghost.check_if_busy()
                action_object = self.action_queue[actor_ghost_name]

                complete = action_object.check_if_complete()
                if complete:
                    if not action_object.waiting_on_animation:
                        action_object.reset()
                        remove_list.append(actor_ghost_name)
                else:
                    if not is_busy:
                        current_room = self.get_room(actor_ghost.spawn_room)
                        current_move = action_object.sequence[action_object.current_action][1]

                        action_type = current_move[0]
                        direction = current_move[1]

                        can_act = True
                        if action_type == "move":
                            can_act = self.gc.position_manager.check_if_feature_can_move(actor_ghost, direction, current_room)
                            if can_act:
                                self.execute_action_step(actor_ghost_name, action_object)
                            else:
                                self.change_feature_facing(actor_ghost_name, direction)

                        if action_type == "slide":
                            self.execute_action_step(actor_ghost_name, action_object)

        for actor_ghost_name in remove_list:
            if len(self.recently_completed_actions) >= 10:
                self.recently_completed_actions.pop(0)
                self.recently_completed_actions.append(self.action_queue.pop(actor_ghost_name))
            else:
                self.recently_completed_actions.append(self.action_queue.pop(actor_ghost_name))

    def execute_action_step(self, actor_ghost_name, action_object):
        player_name = self.get_player_ghost().unique_name
        if actor_ghost_name == player_name:
            player_avatar = self.gv.get_player_avatar()
            player_ghost = self.get_player_ghost()

            current_animation_name, current_move = action_object.sequence[action_object.current_action]
            action_object.current_action += 1

            if current_animation_name:
                if current_animation_name[0] == "slide":
                    animation = current_animation_name[1]
                    player_avatar.initiate_animation(animation)
                    # self.gv.animation_manager.add_to_anim_in_progress(player_ghost.unique_name)
                    action_object.waiting_on_animation = True

                    def condition(gc):
                        result = False
                        if player_avatar.currently_animating == False:
                            result = True
                        return result

                    def reaction(gc):
                        gc.gs.action_queue[player_ghost.unique_name].waiting_on_animation = False

                    self.gc.game.game_events.add_delayed_prock(condition, reaction)

            action_type = current_move[0]

            if action_type == "move":
                direction = current_move[1]
                x_move = Mundane.direction_feedback(direction, -1, 1, 0, 0)
                y_move = Mundane.direction_feedback(direction, 0, 0, -1, 1)

                target_x = player_ghost.x + x_move
                target_y = player_ghost.y + y_move
                current_room = self.get_current_game_room()
                self.gc.position_manager.move_ghost(player_ghost, current_room, current_room, target_x, target_y)

            if action_type == "slide":
                x_move = current_move[1][0]
                y_move = current_move[1][1]

                target_x = player_ghost.x + x_move
                target_y = player_ghost.y + y_move
                current_room = self.get_current_game_room()
                self.gc.position_manager.move_ghost(player_ghost, current_room, current_room, target_x, target_y)

        else:
            feature_avatar = self.gv.get_feature_avatar(actor_ghost_name)
            actor_ghost = self.get_feature_ghost(actor_ghost_name)

            current_animation_name, current_move = action_object.sequence[action_object.current_action]
            action_object.current_action += 1

            if current_animation_name:
                if current_animation_name[0] == "slide":
                    animation = current_animation_name[1]
                    feature_avatar.initiate_animation(animation)
                    actor_ghost.initiate_animation(current_animation_name)
                    self.gv.animation_manager.add_to_anim_in_progress(actor_ghost.unique_name)
                    action_object.waiting_on_animation = True

                    def condition(gc):
                        result = False
                        if actor_ghost.unique_name not in gc.feature_animations_in_progress:
                            result = True
                        return result

                    def reaction(gc):
                        gc.gs.action_queue[actor_ghost.unique_name].waiting_on_animation = False

                    self.gc.game.game_events.add_delayed_prock(condition, reaction)

                else:
                    animation = self.gv.animation_manager.get_animation(current_animation_name)
                    feature_avatar.initiate_animation(animation)
                    actor_ghost.initiate_animation(current_animation_name)
                    self.gv.animation_manager.add_to_anim_in_progress(actor_ghost.unique_name)
                    action_object.waiting_on_animation = True

                    def condition(gc):
                        result = False
                        if actor_ghost.unique_name not in gc.feature_animations_in_progress:
                            result = True
                        return result

                    def reaction(gc):
                        gc.gs.action_queue[actor_ghost.unique_name].waiting_on_animation = False

                    self.gc.game.game_events.add_delayed_prock(condition, reaction)

            action_type = current_move[0]


            if action_type == "move":
                direction = current_move[1]
                x_move = Mundane.direction_feedback(direction, -1, 1, 0, 0)
                y_move = Mundane.direction_feedback(direction, 0, 0, -1, 1)

                target_x = actor_ghost.x + x_move
                target_y = actor_ghost.y + y_move
                current_room = self.get_room(actor_ghost.spawn_room)
                self.gc.position_manager.move_ghost(actor_ghost, current_room, current_room, target_x, target_y)

            if action_type == "slide":
                x_move = current_move[1][0]
                y_move = current_move[1][1]

                target_x = actor_ghost.x + x_move
                target_y = actor_ghost.y + y_move
                current_room = self.get_room(actor_ghost.spawn_room)
                self.gc.position_manager.move_ghost(actor_ghost, current_room, current_room, target_x, target_y)

            elif action_type == "face":
                direction = current_move[1]
                self.change_feature_ghost_facing(actor_ghost.unique_name, direction)

            elif action_type == "stationary":
                pass

            elif action_type == "hold":
                pass

            elif action_type == "release":
                self.gc.scene_manager.waiting_for_animation_to_finish = False
                self.gc.scene_manager.continue_scene({"x_move": 0, "y_move": 0})

            elif action_type == "outfit_change":
                outfit = current_move[1]
                # TODO: Implement this!

            elif action_type == "dialogue_menu":
                character_talking_to_avatar = self.gc.gs.gv.get_feature_avatar("Cowboy_2")

                details = {"speaker_name": "Jane",
                           "friendship_level": 3,
                           "face_image": self.gv.get_character_face_image(character_talking_to_avatar),
                           "speaker_unique_name": "Jane",
                           "phrase": ["Hi there, I hope that you're having an amazing day!"]}

                self.gc.menu_controller.set_menu(SceneDialogueMenuGhost.BASE, details)
                self.gc.scene_manager.waiting_for_response = True



    def add_pickaxe_door_entry(self, entry_name, entry_object):
        self.pickaxe_door_dict[entry_name] = entry_object

    # region FEATURE CONTROL

    def install_element(self, feature_dict):
        ghost_install = self.install_element_ghost(feature_dict)
        self.gv.install_feature_avatar(ghost_install)

        return ghost_install

    def install_element_ghost(self, feature_dict):
        object_class = self.gd.get_feature_class(feature_dict["species"])
        spawn_facing = self.direction_translations[feature_dict["spawn_facing"]]
        unique_name = feature_dict["species"] + "_" + str(GameSettings.get_unique_ID())
        feature_ghost_object = object_class(self, unique_name, feature_dict["display_name"], feature_dict["function"], feature_dict["spawn_room"], int(feature_dict["spawn_x"]), int(feature_dict["spawn_y"]), spawn_facing, feature_dict["spawn_active"], feature_dict["assigned_sheet_holder"])

        self.add_feature_ghost(unique_name, feature_ghost_object)
        test = self.get_feature_ghost(unique_name)

        return feature_ghost_object

    def create_feature_ghost_class(self, feature_dict):
        if feature_dict["feature_subtype"] == "Friend":
            def class_init(self, gc_input, unique_name, diplay_name, function, spawn_room, spawn_x, spawn_y, spawn_facing, spawn_active, assigned_sheet_holder, base_phrase,
                           good_gift_phrase, bad_gift_phrase, neutral_gift_phrase, bird_hint_phrase, good_gift_list, bad_gift_list, friend_phrase, friend_action, is_friend):
                super(newclass, self).__init__(gc_input, unique_name, diplay_name, function, spawn_room, spawn_x, spawn_y, spawn_facing, spawn_active, assigned_sheet_holder)
                self.gc_input = gc_input
                self.unique_name = unique_name
                self.function = function
                self.spawn_room = spawn_room
                self.spawn_x = spawn_x
                self.spawn_y = spawn_y
                self.spawn_facing = spawn_facing
                self.spawn_active = spawn_active
                self.assigned_sheet_holder = assigned_sheet_holder
                self.display_name = diplay_name
                self.base_phrase = base_phrase
                self.good_gift_phrase = good_gift_phrase
                self.bad_gift_phrase = bad_gift_phrase
                self.neutral_gift_phrase = neutral_gift_phrase
                self.bird_hint_phrase = bird_hint_phrase
                self.good_gift_list = good_gift_list
                self.bad_gift_list = bad_gift_list
                self.friend_phrase = friend_phrase
                friend_action_setup = self.break_out_combined_attr(friend_action)
                self.friend_action = friend_action_setup[0]
                self.friend_action_details = friend_action_setup[1][0]
                self.friend_action_quantity = friend_action_setup[1][1]
                if self.friend_action_quantity != "none":
                    self.friend_action_quantity = int(self.friend_action_quantity)
                else:
                    self.friend_action_quantity = None
                self.is_friend = is_friend
                self.species = feature_dict["species"]
                self.figure_size_x = int(feature_dict["figure_size_x"])
                self.figure_size_y = int(feature_dict["figure_size_y"])
                self.base_size_x = int(feature_dict["base_size_x"])
                self.base_size_y = int(feature_dict["base_size_y"])


                self.run_initialization()

            newclass = type(feature_dict["species"], (getattr(feature_ghost_data_page, feature_dict["feature_subtype"] + "Ghost"),), {"__init__": class_init})
            self.gd.add_feature_class(feature_dict["species"], newclass)
        elif feature_dict["feature_subtype"] == "Character" or feature_dict["feature_subtype"] == "Seller":
            def class_init(self, gc_input, unique_name, diplay_name, function, spawn_room, spawn_x, spawn_y, spawn_facing, spawn_active, assigned_sheet_holder, base_phrase,
                           good_gift_phrase, bad_gift_phrase, neutral_gift_phrase, bird_hint_phrase, good_gift_list, bad_gift_list, friend_phrase, friend_action, is_friend):
                super(newclass, self).__init__(gc_input, unique_name, diplay_name, function, spawn_room, spawn_x, spawn_y, spawn_facing, spawn_active, assigned_sheet_holder)
                self.gc_input = gc_input
                self.unique_name = unique_name
                self.function = function
                self.spawn_room = spawn_room
                self.spawn_x = spawn_x
                self.spawn_y = spawn_y
                self.spawn_facing = spawn_facing
                self.spawn_active = spawn_active
                self.assigned_sheet_holder = assigned_sheet_holder
                self.display_name = diplay_name
                self.base_phrase = base_phrase
                self.good_gift_phrase = good_gift_phrase
                self.bad_gift_phrase = bad_gift_phrase
                self.neutral_gift_phrase = neutral_gift_phrase
                self.bird_hint_phrase = bird_hint_phrase
                self.good_gift_list = good_gift_list
                self.bad_gift_list = bad_gift_list
                self.friend_phrase = friend_phrase
                friend_action_setup = self.break_out_combined_attr(friend_action)
                self.friend_action = friend_action_setup[0]
                self.friend_action_details = friend_action_setup[1][0]
                self.friend_action_quantity = friend_action_setup[1][1]
                if self.friend_action_quantity != "none":
                    self.friend_action_quantity = int(self.friend_action_quantity)
                else:
                    self.friend_action_quantity = None
                self.is_friend = is_friend
                self.species = feature_dict["species"]
                self.figure_size_x = int(feature_dict["figure_size_x"])
                self.figure_size_y = int(feature_dict["figure_size_y"])
                self.base_size_x = int(feature_dict["base_size_x"])
                self.base_size_y = int(feature_dict["base_size_y"])

                self.run_initialization()

            newclass = type(feature_dict["species"], (getattr(feature_ghost_data_page, feature_dict["feature_subtype"] + "Ghost"),), {"__init__": class_init})
            self.gd.add_feature_class(feature_dict["species"], newclass)
        elif feature_dict["feature_subtype"] == "Bird":
            def class_init(self, gc_input, unique_name, diplay_name, function, spawn_room, spawn_x, spawn_y, spawn_facing, spawn_active, assigned_sheet_holder):
                super(newclass, self).__init__(gc_input, unique_name, diplay_name, function, spawn_room, spawn_x, spawn_y, spawn_facing, spawn_active, assigned_sheet_holder)
                self.gc_input = gc_input
                self.unique_name = unique_name
                self.function = function
                self.spawn_room = spawn_room
                self.spawn_x = spawn_x
                self.spawn_y = spawn_y
                self.spawn_facing = spawn_facing
                self.spawn_active = spawn_active
                self.assigned_sheet_holder = assigned_sheet_holder
                self.species = feature_dict["species"]
                self.display_name = diplay_name
                self.figure_size_x = int(feature_dict["figure_size_x"])
                self.figure_size_y = int(feature_dict["figure_size_y"])
                self.base_size_x = int(feature_dict["base_size_x"])
                self.base_size_y = int(feature_dict["base_size_y"])
                self.approach_outfit = feature_dict["ap_outfit"]
                self.approach_word = feature_dict["ap_word"]
                self.approach_angle = feature_dict["ap_angle"]

                self.run_initialization()

            newclass = type(feature_dict["species"], (getattr(feature_ghost_data_page, feature_dict["feature_subtype"] + "Ghost"),), {"__init__": class_init})
            self.gd.add_feature_class(feature_dict["species"], newclass)

        else:
            def class_init(self, gc_input, unique_name, diplay_name, function, spawn_room, spawn_x, spawn_y, spawn_facing, spawn_active, assigned_sheet_holder):
                super(newclass, self).__init__(gc_input, unique_name, diplay_name, function, spawn_room, spawn_x, spawn_y, spawn_facing, spawn_active, assigned_sheet_holder)
                self.gc_input = gc_input
                self.unique_name = unique_name
                self.function = function
                self.spawn_room = spawn_room
                self.spawn_x = spawn_x
                self.spawn_y = spawn_y
                self.spawn_facing = spawn_facing
                self.spawn_active = spawn_active
                self.assigned_sheet_holder = assigned_sheet_holder
                self.species = feature_dict["species"]
                self.display_name = diplay_name
                self.figure_size_x = int(feature_dict["figure_size_x"])
                self.figure_size_y = int(feature_dict["figure_size_y"])
                self.base_size_x = int(feature_dict["base_size_x"])
                self.base_size_y = int(feature_dict["base_size_y"])

                self.run_initialization()

            newclass = type(feature_dict["species"], (getattr(feature_ghost_data_page, feature_dict["feature_subtype"] + "Ghost"),), {"__init__": class_init})
            self.gd.add_feature_class(feature_dict["species"], newclass)

        return feature_dict

    def delete_feature_forever(self, feature_unique_name):
        self.delete_feature_ghost_forever(feature_unique_name)
        self.gv.delete_feature_avatar_forever(feature_unique_name)

    def add_feature_ghost(self, feature_name, feature_object):
        self.feature_ghost_list[feature_name] = feature_object

    def delete_feature_ghost_forever(self, feature_unique_name):
        self.feature_ghost_list.pop(feature_unique_name)

    def change_feature_facing(self, name, direction):
        self.change_feature_ghost_facing(name, direction)
        self.gv.change_feature_avatar_facing(name, direction)

    def change_feature_ghost_facing(self, name, direction):
        self.get_feature_ghost(name).facing = direction

    def get_feature_ghost(self, name):
        return self.feature_ghost_list[name]

    def get_feature_display_name(self, feature_unique_nane):
        ghost = self.get_feature_ghost(feature_unique_nane)
        return ghost.display_name

    def get_all_feature_unique_names(self):
        key_list =[]
        for item in self.feature_ghost_list:
            key_list.append(item)
        return key_list

    def check_if_in_accessible_terrains(self, terrain):
        result = False
        if terrain in self.accessible_terrains:
            result = True
        return result

    def update_accessible_terrains(self, add_list, remove_list):
        for item in add_list:
            self.accessible_terrains.append(item)

        for item in remove_list:
            self.accessible_terrains.remove(item)

    def get_active_features_in_room_ghost_data(self, room_name):
        ghost_location_list = []
        ghost_list = self.feature_ghost_list

        for item in ghost_list.keys():
            item_ghost = self.get_feature_ghost(item)

            if ghost_list[item].current_room == room_name and item_ghost.active:
                ghost_location_list.append(item_ghost)

        return ghost_location_list
    # endregion

    # region ROOM STUFF
    def get_current_room(self):
        return self.gv.game_data.room_data_list[self.current_room]

    def get_current_game_room(self):
        return self.gv.game_data.room_data_list[self.current_game_room]

    def get_current_view_room(self):
        return self.gv.game_data.room_data_list[self.current_view_room]

    def get_room(self, room_name):
        return self.gv.game_data.room_data_list[room_name]

    def set_current_room(self, room_name):
        self.current_room = room_name

    def set_current_game_room(self, room_name):
        self.current_game_room = room_name

    def set_current_view_room(self, room_name):
        self.current_view_room = room_name

    def get_all_features_in_room(self, room_name):
        feature_list = []
        for item in self.feature_ghost_list.values():
            if item.current_room == room_name:
                feature_list.append(item)
        return feature_list
    # endregion

    # region inventory functions
    def get_item_quantity(self, item_name):
        item_dict = self.get_inventory_items("supplies_inventory_menu")
        return item_dict[item_name]["quantity"]

    def get_item_info(self, item_name):
        image = self.gd.item_data_list[item_name].menu_image
        item_size_x = self.gd.item_data_list[item_name].image_size_x
        item_size_y = self.gd.item_data_list[item_name].image_size_y
        return [image, item_size_x, item_size_y]

    def get_key_item_info(self, item_name):
        image = self.gd.key_item_data_list[item_name].menu_image
        item_size_x = self.gd.key_item_data_list[item_name].image_size_x
        item_size_y = self.gd.key_item_data_list[item_name].image_size_y
        return [image, item_size_x, item_size_y]

    def acquire_item(self, item_name, quantity):
        item = self.gc.game_data.item_data_list[item_name]
        current_inventory = self.current_inventory_dictionary
        if item.NAME in current_inventory:
            current_inventory[item.NAME]["quantity"] += quantity
        else:
            current_inventory[item.NAME] = {"name": item.NAME, "quantity": quantity}

    def acquire_key_item(self, key_item_name):
        key_item = self.gc.game_data.key_item_data_list[key_item_name]
        current_inventory = self.current_key_inventory_dictionary
        if key_item.NAME in current_inventory:
            pass
        else:
            current_inventory[key_item.NAME] = {"name": key_item.NAME}

    def acquire_treasure_item(self, treasure_item_name):
        treasure_item = self.gc.game_data.treasure_item_data_list[treasure_item_name]
        current_inventory = self.current_treasure_inventory_dictionary
        if treasure_item.NAME in current_inventory:
            pass
        else:
            current_inventory[treasure_item.NAME] = {"name": treasure_item.NAME}

    def get_inventory_items(self, menu_name):
        result = None
        if menu_name == SuppliesInventoryMenuGhost.BASE:
            result = self.current_inventory_dictionary

        elif menu_name == KeyInventoryMenuGhost.BASE:
            result = self.current_key_inventory_dictionary

        elif menu_name == TreasureInventoryMenuGhost.BASE:
            result = self.current_treasure_inventory_dictionary
        return result

    # endregion

    def game_clock_pass_1_minute(self):
        if self.minute_of_hour < 59:
            self.minute_of_hour += 1
        else:
            self.minute_of_hour = 0
            if self.hour_of_day < 23:
                self.hour_of_day += 1
            else:
                self.hour_of_day = 0

    # region PLAYER CONTROL
    def add_player_ghost(self, player_object):
        self.player_ghost = player_object

    def change_player_ghost_facing(self, direction):
        player_ghost = self.get_player_ghost()
        player_ghost.facing = direction

    def get_player_ghost_location(self):
        player_ghost = self.get_player_ghost()
        player_location = [player_ghost.x, player_ghost.y]
        return player_location

    def get_current_player_elevation(self):
        return self.current_player_elevation

    def set_player_elevation(self, new_elevation):
        self.current_player_elevation = new_elevation

    def get_player_ghost(self):
        return self.feature_ghost_list[self.current_player_unique_name]

    def produce_player_coords(self):
        player_ghost = self.get_player_ghost()
        print(player_ghost.x, player_ghost.y)

    def change_player_facing(self, direction):
        final_facing = direction
        player_ghost = self.get_player_ghost()
        current_facing = player_ghost.facing
        if direction == Direction.MATCH:
            final_facing = current_facing
        elif direction == Direction.SWITCH:
            if current_facing == Direction.DOWN:
                final_facing = Direction.UP
            elif current_facing == Direction.UP:
                final_facing = Direction.DOWN
            elif current_facing == Direction.LEFT:
                final_facing = Direction.RIGHT
            elif current_facing == Direction.RIGHT:
                final_facing = Direction.LEFT
        self.change_player_ghost_facing(final_facing)
        player_avatar = self.gv.get_player_avatar()
        player_avatar.face_feature(final_facing)
    # endregion


class MenuState(object):
    def __init__(self, gs_input):
        self.menu_load_list = [StatMenuGhost, GameModeStatMenuGhost, AcquireMenuGhost, StartMenuGhost,
                               DeveloperMenuGhost, WordsMenuGhost, SellerMenuGhost, SellItemMenuGhost,
                               SubMenuGhost, NumberSelectionMenuGhost, TextInputMenuGhost, SuppliesInventoryMenuGhost,
                               KeyInventoryMenuGhost, DepositMenuGhost, TreasureInventoryMenuGhost, ConversationOptionsMenuGhost,
                               SellerOptionsMenuGhost, GameActionDialogueMenuGhost, SceneDialogueMenuGhost, GuideMenuGhost,
                               ChatMenuGhost, GalleryMenuGhost, OutfitMenuGhost, MapMenuGhost,
                               BasketMenuGhost, PictureMenuGhost, GiftGivingMenuGhost, CharacterAssemblyMenuGhost]

        self.builder_menu_load_list = [RoomSelectMenuGhost, BuilderFunctionsMenuGhost, CharacterSpritesheetViewMenuGhost, ObjectivesCompleterList, SelectedFeatureViewMenuGhost, SpritesheetChooserMenuGhost]
        self.menu_ghost_data_list = {}
        self.gs = gs_input
        self.gc = self.gs.gc  # type: GameController
        self.menu_data_list = {}
        self.static_menus_in_game = [GameActionDialogueMenuGhost.BASE, StatMenuGhost.BASE, GameModeStatMenuGhost.BASE]
        self.static_menus_builder = [GameModeStatMenuGhost.BASE, BuilderFunctionsMenuGhost.BASE, SelectedFeatureViewMenuGhost.BASE]
        self.static_menus = self.static_menus_in_game
        # self.static_menus = [GameActionDialogueMenuGhost.BASE, SpecialMenuGhost.BASE, StatMenuGhost.BASE]
        self.active_menu = []
        self.menu_stack = []
        self.visible_menus = []
        self.start_menu_stack = [SuppliesInventoryMenuGhost.BASE, KeyInventoryMenuGhost.BASE, TreasureInventoryMenuGhost.BASE]

    def switch_stat_menus_mode(self, new_mode):
        if new_mode == Modes.BUILDER:
            self.static_menus = self.static_menus_builder
        elif new_mode == Modes.INGAME:
            self.static_menus = self.static_menus_in_game

    def get_current_menu_layouts(self):
        menu_states = []
        for menu in chain(self.static_menus, self.visible_menus):
            menu_ghost = self.get_menu_ghost(menu)
            menu_avatar = self.gs.gv.get_menu_avatar(menu + "_avatar")
            menu_item = {"base": menu_ghost.BASE,
                         "location_x": menu_avatar.menu_display_details["coordinates"][0],
                         "location_y": menu_avatar.menu_display_details["coordinates"][1],
                         "size_x": menu_avatar.spritesheet_width,
                         "size_y": menu_avatar.spritesheet_height}
            menu_states.append(menu_item)
        return menu_states

    def add_menu_ghost(self, menu_ghost_name, menu_ghost_object):
        self.menu_ghost_data_list[menu_ghost_name] = menu_ghost_object

    def get_menu_ghost(self, menu_name):
        return self.menu_ghost_data_list[menu_name + "_ghost"]

    def get_active_menu(self):
        if len(self.menu_stack) >= 1:
            active_menu = self.menu_ghost_data_list[self.menu_stack[0] + "_ghost"]
        else:
            active_menu = None
        return active_menu

    # region MENU DISPLAY LOGISTICS
    def get_menu_items(self, menu_name):
        result = None
        if menu_name == SuppliesInventoryMenuGhost.BASE:
            result = self.gs.current_inventory_dictionary

        elif menu_name == KeyInventoryMenuGhost.BASE:
            result = self.gs.current_key_inventory_dictionary

        elif menu_name == TreasureInventoryMenuGhost.BASE:
            result = self.gs.current_treasure_inventory_dictionary
        return result

    def get_menu_items_list(self, menu_name):
        items_list = self.get_menu_items(menu_name)
        return items_list

    def add_menu_to_stack(self, menu_to_add):
        self.menu_stack.insert(0, menu_to_add)
        self.add_menu_to_visible(menu_to_add)

    def add_static_menu(self, menu_to_add_base):
        self.static_menus.append(menu_to_add_base)

    def remove_static_menu(self, menu_to_remove_base):
        self.static_menus.remove(menu_to_remove_base)

    def add_menu_to_visible(self, menu_to_add):
        chosen_menu = self.get_menu_ghost(menu_to_add)
        self.visible_menus.insert(0, menu_to_add)
        if chosen_menu.menu_type == Types.BASE:
            for menu in self.visible_menus:
                if (menu != menu_to_add) and (chosen_menu.menu_type == Types.BASE):
                    self.visible_menus.remove(menu)
        else:
            print(chosen_menu.BASE)

    def deactivate_menu(self, menu_to_deactivate):
        self.menu_stack.remove(menu_to_deactivate)
        if menu_to_deactivate in self.visible_menus:
            self.visible_menus.remove(menu_to_deactivate)

        if len(self.menu_stack) == 0:
            if menu_to_deactivate == SceneDialogueMenuGhost.BASE:
                self.gs.gc.game.set_active_keyboard_manager(InSceneKeyboardManager.ID)
            else:
                if self.gs.gc.game.mode == Modes.INGAME:
                    self.gs.gc.game.set_active_keyboard_manager(InGameKeyboardManager.ID)
                elif self.gs.gc.game.mode == Modes.BUILDER:
                    self.gs.gc.game.set_active_keyboard_manager(BuilderKeyboardManager.ID)
    # endregion


class ObjectiveTracker(object):
    def __init__(self, gs_input):
        self.gs = gs_input #type: GameState
        self.gc = self.gs.gc  # type: GameController
        self.objective_dict = {"catch a cat": Objective(self, "catch a cat"),
                               "throw a ball": Objective(self, "throw a ball"),
                               "each some pizza": Objective(self, "each some pizza"),
                               "fly to moon": Objective(self, "fly to moon"),
                               "roll a die": Objective(self, "roll a die"),
                               "double or nothing": Objective(self, "double or nothing"),
                               "cheat at darts": Objective(self, "cheat at darts"),
                               "feel sad for a while": Objective(self, "feel sad for a while"),
                               "discover evil": Objective(self, "discover evil"),
                                "go to mall": Objective(self, "go to mall"),
                                "bear bad news": Objective(self, "bear bad news")}

    def add_objective_to_dict(self, objective_name, objective_object):
        self.objective_dict[objective_name] = objective_object

    def make_objective_complete(self, objective_name):
        self.objective_dict[objective_name].make_complete()

    def make_objective_incomplete(self, objective_name):
        self.objective_dict[objective_name].make_incomplete()

    def make_objective_test_complete(self, objective_name):
        self.objective_dict[objective_name].make_test_complete()

    def make_objective_test_incomplete(self, objective_name):
        self.objective_dict[objective_name].make_test_incomplete()

    def return_list_of_all_objective_names(self):
        objective_names_list = list(self.objective_dict.keys())
        return objective_names_list

    def implement_feature_transition(self, transition_object):
        feature_ghost = self.gc.gs.get_feature_ghost(transition_object.attached_ghost)
        changes_dict = transition_object.changes_dict
        change_keys_list = changes_dict.keys()
        for change in change_keys_list:
            if change == "location":
                pass
            if change == "active":
                pass
            if change == "new_image":
                pass
            if change == "facing":
                pass
            if change == "dialogue_set":
                pass


class ConditionChecker(object):
    def __init__(self, gs_input):
        self.gs = gs_input #type: GameState
        self.gc = self.gs.gc  # type: GameController

    def check_player_on_tile(self, room_name, coords_list):
        result = False
        pl = self.gs.get_player_ghost()
        current_room = self.gs.get_current_game_room()
        if room_name == current_room:
            for tile in coords_list:
                if pl.x == tile[0] and pl.y == tile[1]:
                    result = True
        else:
            pass

        return result

    def check_clock_time(self, hour_from, minute_from, hour_to, minute_to):
        result = False
        if not hour_from:
            if minute_to >= self.gs.minute_of_hour >= minute_from:
                result = True
        elif not minute_from:
            if hour_to >= self.gs.hour_of_day >= hour_from:
                result = True
        elif hour_from <= self.gs.hour_of_day <= hour_to:
            if self.gs.hour_of_day == hour_to and minute_to >= self.gs.minute_of_hour >= minute_from:
                result = True
            elif hour_from < self.gs.hour_of_day < hour_to:
                result = True
            else:
                pass
        else:
            pass

        return result

    def check_if_word_in_posted_notice(self, source_word):
        result = False
        items = self.gs.ms.menu_ghost_data_list[GameActionDialogueMenuGhost.NAME].menu_item_list
        for phrase in items:
            for match_word in phrase.split():
                if source_word == str(match_word):
                    result = True

        return result


class GameData(object):
    def __init__(self):
        self.prop_avatar_list = {}
        self.decoration_data_list = {}
        self.bird_master_list = ["Meadowlark", "Nuthatch", "Crow", "Tanager", "Starling", "Saw-whet_Owl", "Barred_Owl", "Great_Horned_Owl", 'Nighthawk',
                "Blackbird", "Junko", "Flycatcher", "Wood_Peewee", "Thrush", "Robin", "Goldfinch", "Cormorant", "Seagull", "Coot", "Green_Heron",
                "Kingfisher", "Redwing_Blackbird", "Mallard", "Murrelet", "Harlequin_Duck"]

        self.feature_class_dict = {}
        self.sound_dict = {}
        self.terrain_dict = {0: "soil",
                             1: "water",
                             2: "mud",
                             3: "wall"}
        self.sound_reference_dict = {}
        self.action_dict = {}
        self.room_data_list = {}
        self.door_data_list = {}
        self.keyboard_manager_data_list = {}
        self.overlay_data_list = {}
        self.temp_item_data_list = {}
        self.key_item_data_list = {}
        self.treasure_item_data_list = {}
        self.goal_data_list = {}
        self.outfit_data_list = {}
        self.animation_list = {}

        self.prop_sheet_holder_list = {}
        self.character_sheet_holder_list = {}
        self.bird_sheet_holder_list = {}
        self.deco_sheet_holder_list = {}
        self.error_sheet_holder_list = {}


        self.item_data_list = {}
        self.key_item_data_list = {}
        self.bird_page_data_list = {}

        # self.character_spritesheets_dict = {}

    def get_sheet_holder_list(self, type):
        if type == Types.PROP:
            chosen_list = self.prop_sheet_holder_list
        elif type == Types.CHARACTER:
            chosen_list = self.character_sheet_holder_list
        elif type == Types.BIRD:
            chosen_list = self.bird_sheet_holder_list
        elif type == Types.DECO:
            chosen_list = self.deco_sheet_holder_list
        elif type == Types.ERROR:
            chosen_list = self.error_sheet_holder_list
        else:
            chosen_list = self.character_sheet_holder_list
        return chosen_list

    def add_sheet_holder(self, type, sheet_holder_name, sheet_holder_object):
        chosen_list = self.get_sheet_holder_list(type)
        chosen_list[sheet_holder_name] = sheet_holder_object

    def get_sheet_holder(self, type, sheet_holder_name):
        chosen_list = self.get_sheet_holder_list(type)
        chosen_sheet = chosen_list.get(sheet_holder_name)

        return chosen_sheet

    def get_all_sheet_holders_of_type(self, type):
        chosen_list = self.get_sheet_holder_list(type)
        return chosen_list

    def delete_sheet_holder_from_dict(self, type, sheet_holder_name):
        chosen_list = self.get_sheet_holder_list(type)
        del chosen_list[sheet_holder_name]

    # def delete_character_spritesheet_from_dict(self, sheet_name):
    #     del self.character_spritesheets_dict[sheet_name]

    def get_terrain_number_or_word(self, number, word):
        word_result = None
        number_result = None
        if number is not None:
            word_result = self.terrain_dict[number]

        if word is not None:
            number_result = next(k for k, v in self.terrain_dict.items() if v == word)

        return number_result, word_result

    def add_feature_class(self, item_name, item_object):
        self.feature_class_dict[item_name] = item_object

    def add_action(self, item_name, item_object):
        self.action_dict[item_name] = item_object

    def get_action(self, item_name):
        return self.feature_class_dict[item_name]

    def get_feature_class(self, item_name):
        return self.feature_class_dict[item_name]

    def add_sound_reference(self, item_name, item_object):
        self.sound_reference_dict[item_name] = item_object

    def get_sound(self, item_name):
        return self.sound_dict[item_name]

    def add_sound_object(self, item_name, item_object):
        self.sound_dict[item_name] = item_object

    def add_key_item_data(self, item_name, item_object):
        self.key_item_data_list[item_name] = item_object

    def add_treasure_item_data(self, item_name, item_object):
        self.treasure_item_data_list[item_name] = item_object

    def add_bird_page_data(self, page_name, page_object):
        self.bird_page_data_list[page_name] = page_object

    def add_item_data(self, item_name, item_object):
        self.item_data_list[item_name] = item_object

    def add_animation(self, animation_name, animation_object):
        self.animation_list[animation_name] = animation_object

    def add_keyboard_manager_data(self, keyboard_manager_name, keyboard_manager_object):
        self.keyboard_manager_data_list[keyboard_manager_name] = keyboard_manager_object

    def add_room_data(self, room_name, room_object):
        self.room_data_list[room_name] = room_object

    def add_door_data(self, door_name, door_object):
        self.door_data_list[door_name] = door_object

    def add_temp_item_data(self, item_name, item_object):
        self.temp_item_data_list[item_name] = item_object

    def add_overlay_data(self, overlay_name, overlay_object):
        self.overlay_data_list[overlay_name] = overlay_object

    def add_goal_data(self, goal_name, goal_object):
        self.goal_data_list[goal_name] = goal_object

    def add_outfit_data(self, outfit_name, outfit_object):
        self.outfit_data_list[outfit_name] = outfit_object

    # def add_character_spritesheet(self, sheet_name, sheet_image):
    #     self.character_spritesheets_dict[sheet_name] = FeatureSpritesheet(self, sheet_name, sheet_image)

    # def import_all_character_spritesheets(self):
    #     spritesheets_path = "assets/spritesheets/feature_spritesheets/character_spritesheets/"
    #
    #     spritesheets_list = Mundane.get_file_names_from_directory(spritesheets_path)
    #
    #     for item in spritesheets_list:
    #         name = Mundane.split_str_upto_first_underscore(item)
    #         self.add_character_spritesheet(name, item)




class Action(object):
    def __init__(self, direction):
        self.direction = direction
        self.y_change = 0
        self.x_change = 0

        self.vector = 1
        self.changing_variable = self.x_change

        if self.direction == Direction.UP:
            self.y_change = -1

        elif self.direction == Direction.LEFT:
            self.x_change = -1

        elif self.direction == Direction.DOWN:
            self.y_change = 1

        elif self.direction == Direction.RIGHT:
            self.x_change = 1

    def animate(self):
        pass


class Objective(object):
    def __init__(self, ot_input, name):
        self.ot_input = ot_input
        self.name = name
        self.complete = False
        self.test_complete = False

    def make_complete(self):
        self.complete = True

    def make_incomplete(self):
        self.complete = False

    def make_test_complete(self):
        self.complete = True

    def make_test_incomplete(self):
        self.complete = False

