import ctypes
from sdl3 import *
from src.cpu import CPU

SDL_LogError.argtypes = [ctypes.c_int, ctypes.c_char_p, ctypes.c_char_p]  # type: ignore
SDL_LogError.restype = None  # type: ignore


class Window:
    window = None
    window = None
    renderer = None
    texture = None

    height = 640
    width = 320
    scale_x = 10
    scale_y = 10

    def __init__(self, scale_y=10, scale_x=10, height=320, width=640):
        self.scale_x = scale_x
        self.scale_y = scale_y
        self.height = height
        self.width = width

        if not SDL_Init(SDL_INIT_VIDEO):
            SDL_LogError(
                SDL_LOG_CATEGORY_APPLICATION,
                "Couldn't initialize SDL: %s",
                SDL_GetError(),
            )

        window = SDL_CreateWindow(
            ctypes.c_char_p(b"Chip-8 Emulator"),
            self.width,
            self.height,
            SDL_WINDOW_BORDERLESS | SDL_WINDOW_OPENGL,
        )
        if not window:
            SDL_LogError(SDL_LOG_CATEGORY_APPLICATION, "%s", SDL_GetError())

        renderer = SDL_CreateRenderer(window, None)
        if not renderer:
            SDL_LogError(SDL_LOG_CATEGORY_APPLICATION, "%s", SDL_GetError())

        texture = SDL_CreateTexture(
            renderer,
            SDL_PIXELFORMAT_RGBA8888,
            SDL_TEXTUREACCESS_STREAMING,
            self.width,
            self.height,
        )
        if not texture:
            SDL_LogError(SDL_LOG_CATEGORY_APPLICATION, "%s", SDL_GetError())

        self.window = window
        self.window = window
        self.renderer = renderer
        self.texture = texture

    def __del__(self):
        SDL_DestroyWindow(self.window)
        SDL_DestroyRenderer(self.renderer)
        SDL_Quit()

    def render(self, cpu: CPU):
        pixels = ctypes.c_void_p()
        pitch = ctypes.c_int()
        if not SDL_LockTexture(self.texture, None, pixels, pitch):
            print("SDL error: %s\n", SDL_GetError())
            return

        p = ctypes.cast(pixels, ctypes.POINTER(ctypes.c_uint32))
        row_len = pitch.value // 4

        for cy in range(0, 32):
            for cx in range(0, 64):
                color = 0xFFFFFFFF if cpu.VRAM[cy * 64 + cx] else 0xFF000000
                sx0 = cx * self.scale_x
                sy0 = cy * self.scale_y

                for oy in range(0, self.scale_y):
                    base = (sy0 + oy) * row_len + sx0
                    for ox in range(self.scale_x):
                        p[base + ox] = color

        SDL_UnlockTexture(self.texture)
        SDL_RenderClear(self.renderer)
        SDL_RenderTexture(self.renderer, self.texture, None, None)
        SDL_RenderPresent(self.renderer)
