import pygame

from new_animations import UpdownAnimation, LookAroundAnimation, WalkyAnimationy, RunAnimationy, SpeedWalkyAnimationy, SnapPhotoAnimation, FourFrameAnimation
from spritesheet import Spritesheet
from definitions import Direction, GameSettings, Types, Mundane


class PlayerAvatar(object):
    def __init__(self, image_x, image_y):
        self.species = "Ghosty"
        self.feature_type = Types.ACTOR
        self.unique_name = "Ghosty"
        self.special_designation = "Player"
        self.drawing_priority = 2
        self.character_frame_x = 32
        self.character_frame_y = 48
        self.spritesheet = Spritesheet("player_base_spritesheet", "assets/spritesheets/player_spritesheets/player_green_shirt_spritesheet.png", self.character_frame_x, self.character_frame_y)
        self.text_bubble = Spritesheet("text_bubble_spritesheet", "assets/spritesheets/special_spritesheets/text_bubble_spritesheet.png", 96, 48)
        self.bubble_text = "Fuckers"
        self.bubble_volume = "shout"
        self.showing_bubble = False
        self.spawn_facing = Direction.DOWN
        self.face_image = self.get_face_image()
        self.current_image_x = 0
        self.current_image_y = 0
        self.image_x = image_x
        self.image_y = image_y
        self.size_x = 1
        self.size_y = 1
        base_size_y = 1
        self.image_offset_y = self.character_frame_y - GameSettings.TILESIZE*3/4 - (base_size_y * GameSettings.TILESIZE - GameSettings.TILESIZE)
        self.image_offset_x = (GameSettings.TILESIZE - self.character_frame_x)/2
        self.animation_list = {"walk_front": WalkyAnimationy(Direction.DOWN),
                               "walk_left": WalkyAnimationy(Direction.LEFT),
                               "walk_right": WalkyAnimationy(Direction.RIGHT),
                               "walk_up": WalkyAnimationy(Direction.UP),
                               "run_front": RunAnimationy(Direction.DOWN),
                               "run_left": RunAnimationy(Direction.LEFT),
                               "run_right": RunAnimationy(Direction.RIGHT),
                               "run_up": RunAnimationy(Direction.UP),
                               "up_down": UpdownAnimation(None),
                               "speedwalk_front": SpeedWalkyAnimationy(Direction.DOWN),
                               "speedwalk_left": SpeedWalkyAnimationy(Direction.LEFT),
                               "speedwalk_right": SpeedWalkyAnimationy(Direction.RIGHT),
                               "speedwalk_up": SpeedWalkyAnimationy(Direction.UP),
                               "snap_photo_down": SnapPhotoAnimation(Direction.DOWN),
                               "snap_photo_left": SnapPhotoAnimation(Direction.LEFT),
                               "snap_photo_right": SnapPhotoAnimation(Direction.RIGHT),
                               "snap_photo_up": SnapPhotoAnimation(Direction.UP)}
        self.animation_frame = 0
        self.currently_animating = False
        self.current_animation = None

    def get_face_image(self):
        face = self.spritesheet.get_image(0, 0)
        face = face.subsurface(0, 0, 24, 24)
        face = pygame.transform.scale(face, [24 * 4, 24 * 4])
        return face

    def face_feature(self, direction):
        y_img = Mundane.direction_feedback(direction, 3, 2, 1, 0)
        self.update_avatar_image(0, y_img)


    def initiate_animation(self, animation_obect):
        self.current_animation = animation_obect
        self.currently_animating = True

    def update_avatar_image(self, image_x, image_y):
        self.current_image_x = image_x
        self.current_image_y = image_y

    def reset_to_spawn(self, ghost):
        self.image_x = ghost.spawn_x
        self.image_y = ghost.spawn_y
        self.face_feature(self.spawn_facing)
        self.animation_frame = 0
        self.currently_animating = False
        self.current_animation = None


class FeatureAvatar(object):
    def __init__(self, species, image_x, image_y, unique_name, base_size_x, base_size_y, spawn_facing):
        self.species = species
        self.spawn_facing = spawn_facing
        self.unique_name = unique_name
        self.special_designation = None
        self.drawing_priority = 2
        self.feature_type = Types.DEFAULT
        self.spritesheet = None
        self.spritesheet_name = None
        self.face_image = None
        self.character_frame_x = 24
        self.character_frame_y = 36
        self.current_image_x = 0
        self.current_image_y = 0
        self.current_image_selected = None
        self.image_x = image_x
        self.image_y = image_y
        self.image_offset_y = self.character_frame_y - GameSettings.TILESIZE*3/4 - (base_size_y * GameSettings.TILESIZE - GameSettings.TILESIZE)
        self.image_offset_x = (base_size_x*GameSettings.TILESIZE - self.character_frame_x)/2
        self.animation_list = {}
        self.animation_frame = 0
        self.currently_animating = False
        self.current_animation = None

    def set_currently_selected_image(self):
        self.current_image_selected = self.spritesheet.get_image(self.current_image_x, self.current_image_y)

    def face_feature(self, direction):
        y_img = Mundane.direction_feedback(direction, 3, 2, 1, 0)
        self.update_avatar_image(0, y_img)

    def initiate_animation(self, animation_obect):
        self.current_animation = animation_obect
        self.currently_animating = True

    def update_avatar_image(self, image_x, image_y):
        self.current_image_x = image_x
        self.current_image_y = image_y
        self.set_currently_selected_image()

    def move_avatar(self, x_change, y_change):
        self.image_x += x_change/GameSettings.TILESIZE
        self.image_y += y_change/GameSettings.TILESIZE

    def reset_to_base(self):
        self.face_feature(self.spawn_facing)
        self.animation_frame = 0
        self.currently_animating = False
        self.current_animation = None

    def reset_to_spawn(self, ghost):
        self.image_x = ghost.spawn_x
        self.image_y = ghost.spawn_y
        self.face_feature(self.spawn_facing)
        self.animation_frame = 0
        self.currently_animating = False
        self.current_animation = None

    def set_spritesheet(self, spritesheet_file, sheet_name=None):
        if sheet_name:
            spritesheet_name = sheet_name
        else:
            spritesheet_name = self.species
        self.spritesheet = Spritesheet(self.species + "_base_spritesheet", "assets/spritesheets/feature_spritesheets/" + spritesheet_file +"/" + spritesheet_name + "_spritesheet.png", self.character_frame_x, self.character_frame_y)
        self.spritesheet_name = spritesheet_name
        self.set_currently_selected_image()
        self.face_image = self.get_face_image()

    def run_setup(self, base_size_x, base_size_y, spritesheet_file_name):
        self.set_spritesheet(spritesheet_file_name)
        # self.image_offset_y = self.character_frame_y - GameSettings.TILESIZE*3/4 - (base_size_y * GameSettings.TILESIZE - GameSettings.TILESIZE)
        basic_y_offset = GameSettings.TILESIZE - GameSettings.TILESIZE*2/4 + GameSettings.TILESIZE*1/4
        self.image_offset_y = basic_y_offset + ((base_size_y - 1) * GameSettings.TILESIZE)
        self.image_offset_x = (base_size_x*GameSettings.TILESIZE - self.character_frame_x)/2
        self.face_feature(self.spawn_facing)

    def get_face_image(self):
        face = self.spritesheet.get_image(0, 0)
        face = face.subsurface(0, 0, 24, 24)
        face = pygame.transform.scale(face, [24 * 5, 24 * 5])
        return face


class PropAvatar(FeatureAvatar):
    def __init__(self, species, image_x, image_y, unique_id, base_size_x, base_size_y, spawn_facing):
        super().__init__(species, image_x, image_y, unique_id, base_size_x, base_size_y, spawn_facing)
        self.feature_type = Types.PROP
        self.character_frame_x = 32 * base_size_x
        self.character_frame_y = 32 * base_size_y + 16
        self.image_offset_y = self.character_frame_y - GameSettings.TILESIZE - (base_size_y * GameSettings.TILESIZE - GameSettings.TILESIZE)
        self.run_setup(base_size_x, base_size_y, "prop_spritesheets")
        self.animation_list = {"4_frame": FourFrameAnimation(Direction.DOWN)}

    def run_setup(self, base_size_x, base_size_y, spritesheet_file_name):
        self.spritesheet = Spritesheet(self.species + "_base_spritesheet", "assets/spritesheets/feature_spritesheets/" + spritesheet_file_name +"/" + self.species + "_spritesheet.png", self.character_frame_x, self.character_frame_y)
        basic_y_offset = GameSettings.TILESIZE - GameSettings.TILESIZE*2/4 + GameSettings.TILESIZE*1/4
        self.image_offset_y = basic_y_offset + ((base_size_y - 1) * GameSettings.TILESIZE)
        self.image_offset_x = (base_size_x*GameSettings.TILESIZE - self.character_frame_x)/2
        self.face_image = self.get_face_image()
        self.face_feature(self.spawn_facing)

    def initiate_animation(self, animation_object):
        self.current_animation = animation_object
        self.currently_animating = True


class CharacterAvatar(FeatureAvatar):
    def __init__(self, species, image_x, image_y, unique_id, base_size_x, base_size_y, spawn_facing, sheet_name):
        super().__init__(species, image_x, image_y, unique_id, base_size_x, base_size_y, spawn_facing)
        self.feature_type = Types.ACTOR
        self.character_frame_x = 32
        self.character_frame_y = 48
        self.text_bubble = Spritesheet("text_bubble_spritesheet", "assets/spritesheets/special_spritesheets/text_bubble_spritesheet.png", 96, 48)
        self.bubble_text = "Fuck"
        self.showing_bubble = False
        self.bubble_volume = "shout"
        self.sheet_name = sheet_name
        self.run_setup(base_size_x, base_size_y, "character_spritesheets")

        self.animation_list = {"walk_front": WalkyAnimationy(Direction.DOWN),
                               "walk_left": WalkyAnimationy(Direction.LEFT),
                               "walk_right": WalkyAnimationy(Direction.RIGHT),
                               "walk_up": WalkyAnimationy(Direction.UP),
                               "up_down": UpdownAnimation(None),
                               "look_around": LookAroundAnimation(None),
                               "run_front": RunAnimationy(Direction.DOWN),
                               "run_left": RunAnimationy(Direction.LEFT),
                               "run_right": RunAnimationy(Direction.RIGHT),
                               "run_up": RunAnimationy(Direction.UP),
                               }
        self.step_of_walk_pattern = 0
        self.walk_pattern = [Direction.LEFT, Direction.LEFT, Direction.LEFT, Direction.LEFT, Direction.RIGHT, Direction.RIGHT, Direction.RIGHT, Direction.RIGHT]

    def next_walk_pattern_step(self):
        current_step = self.walk_pattern[self.step_of_walk_pattern]
        if self.step_of_walk_pattern < 7:
            self.step_of_walk_pattern += 1
        else:
            self.step_of_walk_pattern = 0
        return current_step

    def get_face_image(self):
        face = self.spritesheet.get_image(0, 0)
        face = face.subsurface(4, 11, 24, 24)
        face = pygame.transform.scale(face, [24 * 4, 24 * 4])
        return face

    def whisper(self, text):
        self.bubble_text = text
        self.showing_bubble = True

    def set_spritesheet(self, spritesheet_file, sheet_name=None):
        if sheet_name:
            spritesheet_name = sheet_name
        else:
            spritesheet_name = self.species
        self.spritesheet = Spritesheet(self.species + "_base_spritesheet", "assets/spritesheets/feature_spritesheets/" + spritesheet_file +"/" + spritesheet_name + "_spritesheet.png", self.character_frame_x, self.character_frame_y)
        self.spritesheet_name = spritesheet_name
        self.set_currently_selected_image()
        self.face_image = self.get_face_image()

    def run_setup(self, base_size_x, base_size_y, spritesheet_file_name):
        self.set_spritesheet(spritesheet_file_name)
        # self.image_offset_y = self.character_frame_y - GameSettings.TILESIZE*3/4 - (base_size_y * GameSettings.TILESIZE - GameSettings.TILESIZE)
        basic_y_offset = GameSettings.TILESIZE - GameSettings.TILESIZE*2/4 + GameSettings.TILESIZE*1/4
        self.image_offset_y = basic_y_offset + ((base_size_y - 1) * GameSettings.TILESIZE)
        self.image_offset_x = (base_size_x*GameSettings.TILESIZE - self.character_frame_x)/2
        self.face_feature(self.spawn_facing)


class BirdAvatar(FeatureAvatar):
    def __init__(self, species, image_x, image_y, unique_id, base_size_x, base_size_y, spawn_facing):
        super().__init__(species, image_x, image_y, unique_id, base_size_x, base_size_y, spawn_facing)
        self.feature_type = Types.ACTOR
        self.character_frame_x = 32
        self.character_frame_y = 64
        self.text_bubble = Spritesheet("text_bubble_spritesheet", "assets/spritesheets/special_spritesheets/text_bubble_spritesheet.png", 96, 48)
        self.bubble_text = "Fuck"
        self.showing_bubble = False
        self.bubble_volume = "shout"
        self.run_setup(base_size_x, base_size_y, "bird_spritesheets")
        self.option = 0
        self.animation_list = {"up_down": UpdownAnimation(Direction.UP),
                               "look_around": LookAroundAnimation(Direction.RIGHT)}
        # self.animation_list = {"walk_front": SpeedWalkAnimation(Direction.DOWN),
        #                        "walk_left": SpeedWalkAnimation(Direction.LEFT),
        #                        "walk_right": SpeedWalkAnimation(Direction.RIGHT),
        #                        "walk_up": SpeedWalkAnimation(Direction.UP),
        #                        "snap_photo_down": StationaryAnimation(Direction.DOWN),
        #                        "snap_photo_left": StationaryAnimation(Direction.LEFT),
        #                        "snap_photo_right": StationaryAnimation(Direction.RIGHT),
        #                        "snap_photo_up": StationaryAnimation(Direction.UP),
        #                        "peck": BirdAnimation(Direction.DOWN),
        #                        "deedle": DeedleAnimation(Direction.DOWN)}
        self.step_of_walk_pattern = 0
        self.walk_pattern = [Direction.LEFT, Direction.LEFT, Direction.LEFT, Direction.LEFT, Direction.RIGHT, Direction.RIGHT, Direction.RIGHT, Direction.RIGHT]

    def next_walk_pattern_step(self):
        current_step = self.walk_pattern[self.step_of_walk_pattern]
        if self.step_of_walk_pattern < 7:
            self.step_of_walk_pattern += 1
        else:
            self.step_of_walk_pattern = 0
        return current_step

    def get_face_image(self):
        face = self.spritesheet.get_image(0, 0)
        face = face.subsurface(4, 11, 24, 24)
        face = pygame.transform.scale(face, [24 * 5, 24 * 5])
        return face

    def initiate_animation(self, animation_obect):
        self.current_animation = animation_obect
        self.currently_animating = True


class JayAvatar(BirdAvatar):
    def __init__(self, species, image_x, image_y, unique_id, base_size_x, base_size_y, spawn_facing):
        super().__init__(species, image_x, image_y, unique_id, base_size_x, base_size_y, spawn_facing)
        self.feature_type = Types.ACTOR
        self.character_frame_x = 32
        self.character_frame_y = 64
        self.run_setup(base_size_x, base_size_y, "bird_spritesheets")
        self.option = 0
        self.animation_list = {"up_down": UpdownAnimation(Direction.UP),
                               "look_around": LookAroundAnimation(Direction.RIGHT)}
        # self.animation_list = {"walk_front": SpeedWalkAnimation(Direction.DOWN),
        #                        "walk_left": SpeedWalkAnimation(Direction.LEFT),
        #                        "walk_right": SpeedWalkAnimation(Direction.RIGHT),
        #                        "walk_up": SpeedWalkAnimation(Direction.UP),
        #                        "snap_photo_down": StationaryAnimation(Direction.DOWN),
        #                        "snap_photo_left": StationaryAnimation(Direction.LEFT),
        #                        "snap_photo_right": StationaryAnimation(Direction.RIGHT),
        #                        "snap_photo_up": StationaryAnimation(Direction.UP),
        #                        "peck": BirdAnimation(Direction.DOWN),
        #                        "deedle": DeedleAnimation(Direction.DOWN)}
        self.step_of_walk_pattern = 0
        self.walk_pattern = [Direction.LEFT, Direction.LEFT, Direction.LEFT, Direction.LEFT, Direction.RIGHT, Direction.RIGHT, Direction.RIGHT, Direction.RIGHT]

    def next_walk_pattern_step(self):
        current_step = self.walk_pattern[self.step_of_walk_pattern]
        if self.step_of_walk_pattern < 7:
            self.step_of_walk_pattern += 1
        else:
            self.step_of_walk_pattern = 0
        return current_step

    def get_face_image(self):
        face = self.spritesheet.get_image(0, 0)
        face = face.subsurface(4, 11, 24, 24)
        face = pygame.transform.scale(face, [24 * 5, 24 * 5])
        return face

    def initiate_animation(self, animation_obect):
        self.current_animation = animation_obect
        self.currently_animating = True

    def run_setup(self, base_size_x, base_size_y, spritesheet_file_name):
        self.spritesheet = Spritesheet(self.species + "_base_spritesheet", "assets/spritesheets/feature_spritesheets/bird_spritesheets/Canada_Jay2_spritesheet.png", self.character_frame_x, 64)
        # self.image_offset_y = self.character_frame_y - GameSettings.TILESIZE*3/4 - (base_size_y * GameSettings.TILESIZE - GameSettings.TILESIZE)
        basic_y_offset = GameSettings.TILESIZE - GameSettings.TILESIZE*2/4 + GameSettings.TILESIZE*1/4
        self.image_offset_y = basic_y_offset + ((base_size_y - 1) * GameSettings.TILESIZE)
        self.image_offset_x = (base_size_x*GameSettings.TILESIZE - self.character_frame_x)/2
        self.face_image = self.get_face_image()
        self.face_feature(self.spawn_facing)

class DecoAvatar(object):
    def __init__(self, species, image_x, image_y, unique_id, base_size_x, base_size_y, spawn_facing):
        self.feature_type = Types.DECO
        self.species = species
        self.unique_name = unique_id
        self.special_designation = None
        self.drawing_priority = 1
        self.character_frame_x = 32
        self.character_frame_y = 48
        self.current_image_selected = None
        self.spritesheet = Spritesheet(self.species + "_base_spritesheet", "assets/spritesheets/deco_spritesheets/Grass_spritesheet.png", 32, 48)
        self.current_image_x = 0
        self.current_image_y = 0
        self.image_x = image_x
        self.image_y = image_y
        self.size_x = 1
        self.size_y = 1
        self.image_offset_y = self.character_frame_y / 2
        self.image_offset_x = (GameSettings.TILESIZE - self.character_frame_x)/2
        self.animation_list = {}
        self.animation_frame = 0
        self.currently_animating = False
        self.current_animation = None
        self.run_setup(base_size_x, base_size_y)

    def set_currently_selected_image(self):
        self.current_image_selected = self.spritesheet.get_image(self.current_image_x, self.current_image_y)

    def run_setup(self, base_size_x, base_size_y):
        self.spritesheet = Spritesheet(self.species + "_base_spritesheet", "assets/spritesheets/deco_spritesheets/" + self.species + "_spritesheet.png", self.character_frame_x, self.character_frame_y)
        self.set_currently_selected_image()
        basic_y_offset = GameSettings.TILESIZE - GameSettings.TILESIZE*2/4
        self.image_offset_y = basic_y_offset + ((base_size_y - 1) * GameSettings.TILESIZE)
        self.image_offset_x = (base_size_x*GameSettings.TILESIZE - self.character_frame_x)/2

    def reset_to_spawn(self, ghost):
        self.image_x = ghost.spawn_x
        self.image_y = ghost.spawn_y
        self.animation_frame = 0
        self.currently_animating = False
        self.current_animation = None
