import math

class Figure:
    def __init__(self, x, y, color, id_char):
        self.x = x
        self.y = y
        self.color=color
        self.id_char = id_char

FALSE_FIGURE = Figure(-10, -10, 'g', 'g')

class King(Figure):
    def easy_correct(self, x_end, y_end):
        if (abs(x_end-self.x)==1 and self.y==y_end) or (abs(y_end-self.y)==1 and self.x==x_end) or (abs(x_end-self.x)==1 and abs(self.y-y_end)==1):
            return True 
        return False 
    def hard_correct(self, x_end, y_end, figures_on_field):
        return True 

class Queen(Figure):
    def easy_correct(self, x_end, y_end):
        if (self.x==x_end and self.y!=y_end) or (self.y==y_end and self.x!=x_end) or (abs(x_end-self.x)==abs(y_end-self.y)):
            return True 
        return False 
    def hard_correct(self, x_end, y_end, figures_on_field):
        if self.x==x_end:
            for y in range(min(self.y, y_end)+1, max(self.y, y_end)):
                if find_figure(self.x, y, figures_on_field)!=FALSE_FIGURE: return False 
            return True 
        elif self.y==y_end:
            for x in range(min(self.x, x_end)+1, max(self.x, x_end)):
                if find_figure(x, self.y, figures_on_field)!=FALSE_FIGURE: return False 
            return True 
        else:
            for i in range(1, abs(y_end-self.y)):
                if find_figure(self.x+math.copysign(i, x_end-self.x), self.y+math.copysign(i, y_end-self.y), figures_on_field)!=FALSE_FIGURE: return False 
            return True
        
class Bishop(Figure):
    def easy_correct(self, x_end, y_end):
        if abs(x_end-self.x)==abs(y_end-self.y): return True 
        return False 
    def hard_correct(self, x_end, y_end, figures_on_field):
        for i in range(1, abs(y_end-self.y)):
            if find_figure(self.x+math.copysign(i, x_end-self.x), self.y+math.copysign(i, y_end-self.y), figures_on_field)!=FALSE_FIGURE: return False 
        return True

class Knight(Figure):
    def easy_correct(self, x_end, y_end):
        if (abs(x_end-self.x)==1 and abs(y_end-self.y)==2) or (abs(y_end-self.y)==1 and abs(x_end-self.x)==2): 
            return True
        return False
    def hard_correct(self, x_end, y_end, figures_on_field):
        return True 

class Castle(Figure):
    def easy_correct(self, x_end, y_end):
        if (self.x==x_end and self.y!=y_end) or (self.y==y_end and self.x!=x_end): return True 
        return False 
    def hard_correct(self, x_end, y_end, figures_on_field):
        if self.x==x_end:
            for y in range(min(self.y, y_end)+1, max(self.y, y_end)):
                if find_figure(self.x, y, figures_on_field)!=FALSE_FIGURE: return False 
            return True 
        elif self.y==y_end:
            for x in range(min(self.x, x_end)+1, max(self.x, x_end)):
                if find_figure(x, self.y, figures_on_field)!=FALSE_FIGURE: return False 
            return True 

class Pawn(Figure):
    def easy_correct(self, x_end, y_end):
        if x_end == self.x:
            if self.color == 'w':
                if self.y == 1:
                    if y_end - self.y not in (1, 2):
                        return False
                else:
                    if y_end - self.y != 1:
                        return False
            elif self.color == 'b':
                if self.y == 6:
                    if self.y - y_end not in (1, 2):
                        return False
                else:
                    if self.y - y_end != 1:
                        return False
        else:
            if self.color == 'w':
                if not (abs(x_end - self.x) == 1 and y_end - self.y == 1):
                    return False
            elif self.color == 'b':
                if not (abs(x_end - self.x) == 1 and self.y - y_end == 1):
                    return False
        return True
    def hard_correct(self, x_end, y_end, figures_on_field):
        if self.color == 'w' and self.y == 1 and y_end == 3:
            if find_figure(self.x, 2, figures_on_field) != FALSE_FIGURE:
                return False
        elif self.color == 'b' and self.y == 6 and y_end == 4:
            if find_figure(self.x, 5, figures_on_field) != FALSE_FIGURE:
                return False

        if x_end == self.x:
            return find_figure(x_end, y_end, figures_on_field) == FALSE_FIGURE
        else:
            # съедение: на конечной должна быть фигура противника
            target = find_figure(x_end, y_end, figures_on_field)
            return target != FALSE_FIGURE and target.color != self.color



def find_first_figure_position(phrase):
    coords = phrase[:2]
    x = ord(coords[0])-ord('a')
    y = int(coords[1]) - 1
    return x, y

def find_second_figure_position(phrase):
    coords = phrase[2:]
    x = ord(coords[0])-ord('a')
    y = int(coords[1]) - 1
    return x, y


def find_figure(x, y, figures_on_field):
    for i in range(len(figures_on_field)):
        if figures_on_field[i].x==x and figures_on_field[i].y==y:
            return figures_on_field[i]
    return FALSE_FIGURE


def print_field(field):
    for i in field:
        for j in i:
            print(j, end=' ')
        print()

figures_on_field= []
for i in range(8):
    figures_on_field.append(Pawn(i, 1, 'w', 'p'))
    figures_on_field.append(Pawn(i, 6, 'b', 'p'))
for i in [0, 7]:
    figures_on_field.append(Castle(i, 0, 'w', 'C'))
    figures_on_field.append(Castle(i, 7, 'b', 'C'))
for i in [1, 6]:
    figures_on_field.append(Knight(i, 0, 'w', 'H'))
    figures_on_field.append(Knight(i, 7, 'b', 'H'))
for i in [2, 5]:
    figures_on_field.append(Bishop(i, 0, 'w', 'B'))
    figures_on_field.append(Bishop(i, 7, 'b', 'B'))
figures_on_field.append(King(4, 0, 'w', 'K'))
figures_on_field.append(King(4, 7, 'b', 'K'))
figures_on_field.append(Queen(3, 0, 'w', 'Q'))
figures_on_field.append(Queen(3, 7, 'b', 'Q'))
field = [['*' for i in range(8)] for j in range(8)]
for fig in figures_on_field:
    field[fig.x][fig.y] = fig.id_char