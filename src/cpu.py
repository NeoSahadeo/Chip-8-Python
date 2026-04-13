import random
import ctypes


class Register8Bit:
    def __init__(self):
        self._value = 0

    @property
    def value(self) -> int:
        return self._value

    @value.setter
    def value(self, v: int):
        self._value = v & 0xFF


class CPU:
    PC_reg = 0
    SP_reg = 0
    I_reg = 0
    V_regs = [Register8Bit() for _ in range(16)]

    KEY_PRESSED = 0
    SOUND_TIMER = 0
    DELAY_TIMER = 0
    MEMORY = [0] * 4096
    VRAM = [0] * (64 * 32)
    KEYS = [0] * 16
    STACK = [0] * 16

    def __init__(self):
        self.PC_reg = 0x200
        self.KEY_PRESSED = 0xFF
        self.MEMORY = [0] * 4096

        from src.data import font

        for x in range(0, len(font)):
            self.MEMORY[x] = font[x]

    def inc_pc(self, value=2):
        self.PC_reg += value

    def cycle(self):
        opcode = self.MEMORY[self.PC_reg] << 8 | self.MEMORY[self.PC_reg + 1]
        x = (opcode & 0x0F00) >> 8
        y = (opcode & 0x00F0) >> 4
        N = opcode & 0x000F
        NN = opcode & 0x00FF
        NNN = opcode & 0x0FFF
        self.inc_pc()

        # print(f"{opcode:04X}")

        match (opcode >> 12):
            case 0x0:
                if NN == 0xEE:
                    if self.SP_reg > 0:
                        self.SP_reg -= 1
                        self.PC_reg = self.STACK[self.SP_reg]
                elif NN == 0xE0:
                    self.VRAM = [0] * (64 * 32)

            case 0x1:
                self.PC_reg = NNN

            case 0x2:
                if self.SP_reg < 16:
                    self.STACK[self.SP_reg] = self.PC_reg
                    self.SP_reg += 1
                self.PC_reg = NNN

            case 0x3:
                if self.V_regs[x].value == NN:
                    self.inc_pc()

            case 0x4:
                if self.V_regs[x].value != NN:
                    self.inc_pc()

            case 0x5:
                if self.V_regs[x].value == self.V_regs[y].value:
                    self.inc_pc()

            case 0x6:
                self.V_regs[x].value = NN

            case 0x7:
                self.V_regs[x].value += NN

            case 0x8:
                oldx = self.V_regs[x].value
                oldy = self.V_regs[y].value

                match (N):
                    case 0:
                        self.V_regs[x].value = self.V_regs[y].value
                    case 1:
                        self.V_regs[x].value |= self.V_regs[y].value
                        self.V_regs[0xF].value = 0
                    case 2:
                        self.V_regs[x].value &= self.V_regs[y].value
                        self.V_regs[0xF].value = 0
                    case 3:
                        self.V_regs[x].value ^= self.V_regs[y].value
                        self.V_regs[0xF].value = 0
                    case 4:
                        self.V_regs[x].value += self.V_regs[y].value
                        self.V_regs[0xF].value = (
                            self.V_regs[y].value > self.V_regs[x].value
                        )
                    case 5:
                        self.V_regs[x].value = oldx - oldy
                        self.V_regs[0xF].value = oldx >= oldy
                    case 6:
                        self.V_regs[x].value = self.V_regs[y].value >> 1
                        self.V_regs[0xF].value = oldy & 1
                    case 7:
                        self.V_regs[x].value = oldy - oldx
                        self.V_regs[0xF].value = oldy >= oldx
                    case 0xE:
                        self.V_regs[x].value = self.V_regs[y].value << 1
                        self.V_regs[0xF].value = oldy >> 7
            case 0x9:
                if self.V_regs[x].value != self.V_regs[y].value:
                    self.inc_pc()

            case 0xA:
                self.I_reg = NNN

            case 0xB:
                self.PC_reg = NNN + self.V_regs[0].value

            case 0xC:
                self.V_regs[x].value = random.randint(0, 255) & NN

            case 0xD:
                x0 = self.V_regs[x].value
                y0 = self.V_regs[y].value
                self.V_regs[0xF].value = 0

                for row in range(0, N):
                    sprite_byte = self.MEMORY[self.I_reg + row]
                    y = y0 + row

                    if y < 0 or y >= 32:
                        continue

                    base = y * 64

                    for col in range(0, 8):
                        if sprite_byte & (0x80 >> col):
                            x = x0 + col

                            if x < 0 or x >= 64:
                                continue

                            idx = base + x

                            if self.VRAM[idx]:
                                self.V_regs[0xF].value = 1
                            self.VRAM[idx] ^= 1

            case 0xE:
                if NN == 0x9E and self.KEYS[self.V_regs[x].value]:
                    self.inc_pc()
                elif NN == 0xA1 and not self.KEYS[self.V_regs[x].value]:
                    self.inc_pc()

            case 0xF:
                match (NN):
                    case 0x7:
                        self.V_regs[x].value = self.DELAY_TIMER

                    case 0xA:
                        key_pressed = None
                        for i in range(0, 16):
                            if self.KEYS[i]:
                                key_pressed = i

                        if key_pressed is not None:
                            self.V_regs[x].value = key_pressed
                            self.inc_pc()

                    case 0x15:
                        self.DELAY_TIMER = self.V_regs[x].value

                    case 0x18:
                        self.SOUND_TIMER = self.V_regs[x].value

                    case 0x1E:
                        self.I_reg += self.V_regs[x].value

                    case 0x29:
                        self.I_reg = self.V_regs[x].value * 5

                    case 0x33:
                        self.MEMORY[self.I_reg] = int(self.V_regs[x].value / 100)
                        self.MEMORY[self.I_reg + 1] = int(
                            (self.V_regs[x].value / 10) % 10
                        )
                        self.MEMORY[self.I_reg + 2] = self.V_regs[x].value % 10

                    case 0x55:
                        for i in range(0, x + 1):
                            self.MEMORY[self.I_reg + i] = self.V_regs[i].value
                        self.I_reg += x + 1

                    case 0x65:
                        for i in range(0, x + 1):
                            self.V_regs[i].value = self.MEMORY[self.I_reg + i]
                        self.I_reg += x + 1
