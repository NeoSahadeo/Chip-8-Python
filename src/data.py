from sdl3 import *
from src.cpu import CPU


def load_rom(cpu: CPU, dir):
    with open(dir, "rb") as file:
        c = 0
        while c < 0xFFE - 0x200 and c != -1:
            chunk = file.read(1)
            if not chunk:
                break
            cpu.MEMORY[0x200 + c] = int.from_bytes(chunk, "little")
            c += 1


def sdl_to_chip8(key):
    if key == SDLK_1:
        return 0x1
    elif key == SDLK_2:
        return 0x2
    elif key == SDLK_3:
        return 0x3
    elif key == SDLK_C:
        return 0xC
    elif key == SDLK_4:
        return 0x4
    elif key == SDLK_5:
        return 0x5
    elif key == SDLK_6:
        return 0x6
    elif key == SDLK_D:
        return 0xD
    elif key == SDLK_7:
        return 0x7
    elif key == SDLK_8:
        return 0x8
    elif key == SDLK_9:
        return 0x9
    elif key == SDLK_E:
        return 0xE
    elif key == SDLK_A:
        return 0xA
    elif key == SDLK_0:
        return 0x0
    elif key == SDLK_B:
        return 0xB
    elif key == SDLK_F:
        return 0xF
    else:
        return 0xFF


font = [
    # 0
    0xF0,
    0x90,
    0x90,
    0x90,
    0xF0,
    # 1
    0x20,
    0x60,
    0x20,
    0x20,
    0x70,
    # 2
    0xF0,
    0x10,
    0xF0,
    0x80,
    0xF0,
    # 3
    0xF0,
    0x10,
    0xF0,
    0x10,
    0xF0,
    # 4
    0x90,
    0x90,
    0xF0,
    0x10,
    0x10,
    # 5
    0xF0,
    0x80,
    0xF0,
    0x10,
    0xF0,
    # 6
    0xF0,
    0x80,
    0xF0,
    0x90,
    0xF0,
    # 7
    0xF0,
    0x10,
    0x20,
    0x40,
    0x40,
    # 8
    0xF0,
    0x90,
    0xF0,
    0x90,
    0xF0,
    # 9
    0xF0,
    0x90,
    0xF0,
    0x10,
    0xF0,
    # A
    0xF0,
    0x90,
    0xF0,
    0x90,
    0x90,
    # B
    0xE0,
    0x90,
    0xE0,
    0x90,
    0xE0,
    # C
    0xF0,
    0x80,
    0x80,
    0x80,
    0xF0,
    # D
    0xE0,
    0x90,
    0x90,
    0x90,
    0xE0,
    # E
    0xF0,
    0x80,
    0xF0,
    0x80,
    0xF0,
    # F
    0xF0,
    0x80,
    0xF0,
    0x80,
    0x80,
]
