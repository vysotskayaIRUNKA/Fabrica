import serial
import time
import math

# Настройки подключения
PORT = '/dev/ttyACM0'  # Для Windows (например, 'COM3') или для Linux/Mac ('/dev/ttyUSB0')
BAUD_RATE = 115200
step_x = 49.5 #всё измеряется в мм
step_y = 50 #x -- вдоль моторов, у -- поперёк
cell_len = 50
x0 = 32 #расстояние по х от нулевого положения каретки до игровой части, мм
y0 = 47 #расстояние по у от нулевого положения каретки до игровой части, мм

s = serial.Serial(PORT, BAUD_RATE)


def wait_ok(timeout=10.0):
    deadline = time.time() + timeout
    while time.time() < deadline:
        line = s.readline().decode('utf-8', errors='ignore').strip()
        if not line:
            continue
        if line.startswith('ok'):
            return
        if line.startswith('error') or line.startswith('ALARM'):
            raise Exception(f"GRBL: {line}")
        # [MSG:...], <...> — игнорируем
    raise Exception("Таймаут ожидания ok от GRBL")

def init():
    print("Подключение к GRBL...")
    s.write(b"\r\n\r\n")
    time.sleep(2)
    s.write(b'$X\n')
    s.flushInput() 
def deinit():
    s.close()

def export_command(param, char):
    s.write(('G91 %s%.2f F50\n'% (char, param)).encode('utf-8') )
    time.sleep(2)
    #wait_ok()


def remove(x, y):
    first_movement_x = (x0 + x*cell_len + cell_len/2)/step_x
    first_movement_y = (y0+ y*cell_len + cell_len/2)/step_y
    export_command(-1*first_movement_x, 'x')
    export_command(-1*first_movement_y, 'y')
    magnet('on')
    time.sleep(0.5)
    export_command(math.copysign(cell_len/(2*step_y), y-3.5), 'y')
    if x>3.5:
        s.write(('G91 X-%.2f F50\n' % ((8.5-x)*cell_len/step_x)).encode('utf-8'))
        time.sleep(2)
    else:
        s.write(('G91 X%.2f F50\n' % ((2.5+x)*cell_len/step_x)).encode('utf-8')) #возмоно стоит уменьшить число 2.5, по ощущениям из крайней клетки был въеб в край
        time.sleep(2)
    #wait_ok
    magnet('off')
    return_cart_back()


def return_cart_back():
    export_command(-10/step_x, 'x')
    s.write('$H\n'.encode('utf-8'))
    time.sleep(2)
    #wait_ok()
def magnet(input):
    #s.write('$X\n'.encode('utf-8'))

    if input=='on':
        s.write('M9\n'.encode('utf-8'))
    elif input=='off':
        s.write('M8\n'.encode('utf-8'))
    time.sleep(0.2)
    #wait_ok()




def move(x, y, x_end, y_end):
    #выход на первоначальное положение фигуры
    first_movement_x = (x0 + x*cell_len + cell_len/2)/step_x
    first_movement_y = (y0+ y*cell_len + cell_len/2)/step_y
    export_command(-1*first_movement_x, 'x')
    export_command(-1*first_movement_y, 'y')
    magnet('on')
    time.sleep(0.5)
    delta_x = x_end - x 
    delta_y = y_end - y 
    #выезд фигуры на границу клетки
    if delta_x!=0:
        export_command(-1*math.copysign(cell_len/(2*step_x), delta_x), 'x')
    else:
        sign = 1 if x>=3.5 else -1
        export_command(sign*cell_len/(2*step_x), 'x')
    #перемещение по у
    export_command(-1*(delta_y*cell_len+math.copysign( cell_len/2, 3.5-y_end))/step_y, 'y')
    if delta_x!=0:
        #перемещение по х
        export_command(-1*(delta_x*cell_len-math.copysign(cell_len/2, delta_x))/step_x, 'x')
        #заезд в клетку
        export_command(math.copysign(cell_len/(2*step_y), 3.5-y_end), 'y')
    else:
        #заезд в клетку
        export_command(-1*sign*cell_len/(2*step_x), 'x')
        export_command(math.copysign(cell_len/(2*step_y), delta_y), 'y')
    magnet('off')
    time.sleep(0.5)

    return_cart_back()

    
    
    
    


 


#with open(GCODE_FILE, 'r') as f:
#    for line in f:
#        l = line.strip() # Удаляем лишние пробелы и переносы строки
#        if not l or l.startswith('('): 
#            continue # Пропускаем пустые строки и комментарии
#        
#        print(f"Отправка: {l}")
#        s.write((l + '\n').encode('utf-8')) # Отправляем команду в GRBL
#        
#        # Ждем ответа от контроллера
#        grbl_out = s.readline() 
#        print(f"Ответ: {grbl_out.decode('utf-8').strip()}")
