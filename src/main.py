import os
import time
from time import sleep
import ctypes
from sdl3 import *
from src.display import Window
from src.cpu import CPU
from src.data import load_rom, sdl_to_chip8
from src.audio import Sound

rom_locs = ["./roms"]


def list_roms():
    roms_found: dict = {"count": 0}
    for p in rom_locs:
        for root, dirs, files in os.walk(p):
            dirs.sort()
            files.sort()
            for f in files:
                if f.__contains__(".ch8"):
                    export_name = f"[{roms_found["count"]}] {f}"
                    roms_found[export_name] = {
                        "id": roms_found["count"],
                        "path": os.path.join(root, f),
                    }
                    roms_found["count"] += 1
    return roms_found


def main():
    all_roms = list_roms()
    for x in list(all_roms)[1:]:
        print(x)

    user_input = None
    while True:
        user_input
        user_input = int(input("ROM Choice: ").strip().lower())
        if user_input >= 0 and user_input <= all_roms["count"]:
            break
        print("Invalid choice")

    cpu = CPU()
    load_rom(cpu, all_roms[list(all_roms)[1:][user_input]]["path"])

    window = Window()
    sound = Sound()

    IPS = 700
    FPS = 60
    CYCLES_PER_FRAME = int(IPS / FPS)
    frame_time = 1.0 / FPS
    last_time = time.perf_counter()
    timer_accumulator = 0.0

    event = SDL_Event()
    running = True

    while running:
        now = time.perf_counter()
        dt = now - last_time
        last_time = now

        while SDL_PollEvent(event):
            if event.type == SDL_EVENT_QUIT:
                running = False

            elif event.type == SDL_EVENT_KEY_DOWN:
                chip8_key = sdl_to_chip8(event.key.key)
                if chip8_key < 16:
                    cpu.KEYS[chip8_key] = 1

            elif event.type == SDL_EVENT_KEY_UP:
                chip8_key = sdl_to_chip8(event.key.key)
                if chip8_key < 16:
                    cpu.KEYS[chip8_key] = 0

        for _ in range(CYCLES_PER_FRAME):
            cpu.cycle()

        timer_accumulator += dt
        while timer_accumulator >= 1.0 / 60.0:
            timer_accumulator -= 1.0 / 60.0
            if cpu.DELAY_TIMER > 0:
                cpu.DELAY_TIMER -= 1

            if cpu.SOUND_TIMER > 0:
                cpu.SOUND_TIMER -= 1
                sound.stop()
                sound.play()
            else:
                sound.stop()

        window.render(cpu)

        elapsed = time.perf_counter() - now
        sleep_time = frame_time - elapsed
        if sleep_time > 0:
            sleep(sleep_time)


if __name__ == "__main__":
    main()
