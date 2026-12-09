import math
import figures as fig
import arduino_work as ard
import time
import audio


def GENERAL_move_correct(phrase, figures_on_field):
    if len(phrase)!=4 or (phrase[0]<'a' or phrase[0]>'h') or (int(phrase[1])<1 or int(phrase[1])>8) or (phrase[2]<'a' or phrase[2]>'h') or (int(phrase[3])<1 or int(phrase[3])>8): return False
    x, y = fig.find_first_figure_position(phrase)
    figure_to_move = fig.find_figure(x, y, figures_on_field)
    if figure_to_move==fig.FALSE_FIGURE: 
        return False
    x_end, y_end = fig.find_second_figure_position(phrase)
    mb_figure_in_the_end = fig.find_figure(x_end, y_end, figures_on_field)
    if mb_figure_in_the_end!=fig.FALSE_FIGURE and mb_figure_in_the_end.color==figure_to_move.color:
        return False
    if not(figure_to_move.easy_correct(x_end, y_end)):
        return False
    if not(figure_to_move.hard_correct(x_end, y_end, figures_on_field)):
        return False
    return True

def make_move(phrase, figures_on_field, field):
    x, y = fig.find_first_figure_position(phrase)
    figure_to_move = fig.find_figure(x, y, figures_on_field)
    x_end, y_end = fig.find_second_figure_position(phrase)
    if fig.find_figure(x_end, y_end, figures_on_field)!=fig.FALSE_FIGURE:
        figure_to_eat = fig.find_figure(x_end, y_end, figures_on_field)
        figures_on_field.remove(figure_to_eat)
        ard.remove(x_end, y_end)
    figure_to_move.x, figure_to_move.y = x_end, y_end 
    field[x][y]='*'
    field[x_end][y_end]=figure_to_move.id_char 
    ard.move(x, y, x_end, y_end)

def get_phrase():
    """Возвращает ход из голоса; 'stop' → 'end'."""
    while True:
        move = audio.listen()
        if move == 'stop':
            return 'end'
        if move == 'cancel':
            print('  → Отмена.')
            continue
        print(f'  → ХОД: {move}')
        return move



ard.init()
ard.magnet('off')
ard.return_cart_back()
fig.print_field(fig.field)
#phrase = input()
phrase = get_phrase()
while phrase!='end':
    while not(GENERAL_move_correct(phrase, fig.figures_on_field)): 
        print('Incorrect move')
        phrase = get_phrase()
    make_move(phrase, fig.figures_on_field, fig.field)
    fig.print_field(fig.field)
    phrase = get_phrase()
ard.deinit()
print("Game ended")
