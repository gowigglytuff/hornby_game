from new_animations import UpdownAnimation, LookAroundAnimation, WalkyAnimationy, RunAnimationy, SpeedWalkyAnimationy, SnapPhotoAnimation, FourFrameAnimation
from spritesheet import Spritesheet
from definitions import Direction, GameSettings, Types, Mundane


class FeatureAvatar(object):
    def __init__(self, species, image_x, image_y, unique_name, base_size_x, base_size_y, spawn_facing, sheet_name):
        self.species = species
        self.spawn_facing = spawn_facing
        self.unique_name = unique_name
        self.special_designation = None
        self.drawing_priority = 2
        self.feature_type = Types.DEFAULT
        self.face_image = None
        self.sheet_name = sheet_name
        self.character_frame_x = 24
        self.character_frame_y = 36
        self.current_image_x = 0
        self.current_image_y = 0
        self.current_image_selected = None
        self.image_x = image_x
        self.image_y = image_y
        self.image_offset_y = None
        self.image_offset_x = None
        self.animation_list = {}
        self.animation_frame = 0
        self.currently_animating = False
        self.current_animation = None

    def set_sheet(self, sheet_name):
        self.sheet_name = sheet_name

    def face_feature(self, direction):
        y_img = Mundane.direction_feedback(direction, 3, 2, 1, 0)
        self.update_avatar_image(0, y_img)

    def initiate_animation(self, animation_obect):
        self.current_animation = animation_obect
        self.currently_animating = True

    def update_avatar_image(self, image_x, image_y):
        self.current_image_x = image_x
        self.current_image_y = image_y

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

    def run_setup(self, base_size_x, base_size_y):
        basic_y_offset = GameSettings.TILESIZE - GameSettings.TILESIZE*2/4 + GameSettings.TILESIZE*1/4
        self.image_offset_y = basic_y_offset + ((base_size_y - 1) * GameSettings.TILESIZE)
        self.image_offset_x = (base_size_x*GameSettings.TILESIZE - self.character_frame_x)/2
        self.face_feature(self.spawn_facing)


class PropAvatar(FeatureAvatar):
    def __init__(self, species, image_x, image_y, unique_name, base_size_x, base_size_y, spawn_facing, sheet_name):
        super().__init__(species, image_x, image_y, unique_name, base_size_x, base_size_y, spawn_facing, sheet_name)
        self.feature_type = Types.PROP
        self.feature_subtype = Types.PROP
        self.character_frame_x = 32 * base_size_x
        self.character_frame_y = 32 * base_size_y + 16
        self.image_offset_y = self.character_frame_y - GameSettings.TILESIZE - (base_size_y * GameSettings.TILESIZE - GameSettings.TILESIZE)
        self.run_setup(base_size_x, base_size_y)
        self.animation_list = {"4_frame": FourFrameAnimation(Direction.DOWN)}


class CharacterAvatar(FeatureAvatar):
    def __init__(self, species, image_x, image_y, unique_name, base_size_x, base_size_y, spawn_facing, sheet_name):
        super().__init__(species, image_x, image_y, unique_name, base_size_x, base_size_y, spawn_facing, sheet_name)
        self.feature_type = Types.ACTOR
        self.feature_subtype = Types.CHARACTER
        self.character_frame_x = 32
        self.character_frame_y = 48
        self.text_bubble = Spritesheet("text_bubble_spritesheet", "assets/spritesheets/special_spritesheets/text_bubble_spritesheet.png", 96, 48)
        self.bubble_text = "Fuck"
        self.showing_bubble = False
        self.bubble_volume = "shout"
        self.run_setup(base_size_x, base_size_y)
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

    def whisper(self, text):
        self.bubble_text = text
        self.showing_bubble = True


class BirdAvatar(FeatureAvatar):
    def __init__(self, species, image_x, image_y, unique_name, base_size_x, base_size_y, spawn_facing, sheet_name):
        super().__init__(species, image_x, image_y, unique_name, base_size_x, base_size_y, spawn_facing, sheet_name)
        self.feature_type = Types.ACTOR
        self.feature_subtype = Types.BIRD
        self.character_frame_x = 32
        self.character_frame_y = 64
        self.text_bubble = Spritesheet("text_bubble_spritesheet", "assets/spritesheets/special_spritesheets/text_bubble_spritesheet.png", 96, 48)
        self.bubble_text = "Fuck"
        self.showing_bubble = False
        self.bubble_volume = "shout"
        self.run_setup(base_size_x, base_size_y)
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


class DecoAvatar(FeatureAvatar):
    def __init__(self, species, image_x, image_y, unique_name, base_size_x, base_size_y, spawn_facing, sheet_name):
        super().__init__(species, image_x, image_y, unique_name, base_size_x, base_size_y, spawn_facing, sheet_name)
        self.feature_type = Types.DECO
        self.feature_subtype = Types.DECO
        self.drawing_priority = 1
        self.character_frame_x = 32
        self.character_frame_y = 48
        self.run_setup(base_size_x, base_size_y)
        self.image_offset_y = self.character_frame_y - 33
        self.image_offset_x = (GameSettings.TILESIZE - self.character_frame_x)/2
