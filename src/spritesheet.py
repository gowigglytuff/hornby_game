import pygame


class Spritesheet(object):
    def __init__(self, spritesheet_name, filename_or_surface, width, height, max_img_num=None):
        if isinstance(filename_or_surface, str):
            self.sheet = pygame.image.load(filename_or_surface).convert_alpha()
        elif isinstance(filename_or_surface, pygame.Surface):
            self.sheet = filename_or_surface
        self.width = width
        self.height = height
        self.spritesheet_name = spritesheet_name

        if max_img_num is not None:
            self.max_img_num = max_img_num
        else:
            self.max_img_num = (self.sheet.get_width()/self.width) * (self.sheet.get_height()/self.height)
        assert self.sheet.get_width() % self.width == 0
        assert self.sheet.get_height() % self.height == 0

        # Load a specific image from a specific rectangle

    def image_at(self, rectangle, transparent=True):
        # "Loads image from x,y,x+offset,y+offset"
        rect = pygame.Rect(rectangle)
        image = pygame.Surface(rect.size).convert()
        image.blit(self.sheet, (0, 0), rect)
        if transparent:
            colorkey = image.get_at((0, 0))
            image.set_colorkey(colorkey, pygame.RLEACCEL)
        return image

    def get_image(self, img_x, img_y, transparent=True):
        '''
        Returns the nth image in the spritesheet
        :param img_num: number image in spritesheet
        :type img_num: int
        :return:
        '''

        if transparent:
            chosen_img = self.image_at((img_x*self.width, img_y*self.height, self.width, self.height))
        else:
            chosen_img = self.image_at((img_x * self.width, img_y * self.height, self.width, self.height), transparent=False)
        return chosen_img # type: pygame.Surface

    def get_w_h(self):
        w = self.sheet.get_width()
        h = self.sheet.get_height()
        return (w, h)

    @classmethod
    def get_w_h(cls, filename):
        sheet = pygame.image.load(filename).convert_alpha()
        w = sheet.get_width()
        h = sheet.get_height()
        return (w, h)


class SheetHolder(object):
    def __init__(self, item_name, feature_type, spritesheet, number_images_x, number_images_y):
        self.item_name = item_name
        self.feature_type = feature_type
        self.spritesheet = spritesheet
        self.number_images_x = number_images_x
        self.number_images_y = number_images_y
