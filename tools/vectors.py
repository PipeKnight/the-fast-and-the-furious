"""Find the vector programs in the player's own boot program, so that the setup compiles them before the game needs them.

The game keeps its vector code unpacked in the boot program, as the upload commands (VIF MPG) that it later sends to the vector unit. The setup
plays only one race, and other scenes start other programs. A program can start at the head of an uploaded module and behind every end, jump and
call: there the game goes on with the next start command, enters through a table of jumps, or comes back from a routine. Some calls are made by
hand: the program puts the number of a place just ahead into a register and branches; the routine comes back to that place. Behind a stop or a jump
there can also be pairs that do nothing, and the program begins behind them. The start of a loop counts too. Checked against the 95 programs
that the first race starts: all are in the list. No address is written down here, so other versions of the disc work as well.

The method is the one of my TOCA Race Driver ports, with a shorter list of places. The calls made by hand and the check for data
that looks like a command come from my port of WRC II Extreme (e15b7bb), the file from my WRC 1 port (a5d61be)."""
import struct

MEMORY = 16384  # bytes of code memory of vector unit 1
JUMPS = (0x20, 0x21, 0x24, 0x25)  # B, BAL, JR, JALR
B, IADDIU = 0x20, 8
AHEAD = 16  # instructions between such a number and its place, at most
IDLE = 0x8000033C, 0x2FF  # both halves do nothing


def upload(program, at):
    """Where the upload command at this offset puts its code, the code's offset and its size; None if there is no such command.

    No instruction has a command's number in the top byte of its upper half. Where one stands there, the first "command" was data, and it must not
    swallow the real one inside."""
    if at + 4 > len(program):
        return None
    word, = struct.unpack_from("<I", program, at)
    size, to = (word >> 16 & 255 or 256) * 8, (word & 0xFFFF) * 8
    if word >> 24 & 127 != 0x4A or to + size > MEMORY or at + 4 + size > len(program):
        return None
    return None if any(top & 127 == 0x4A for top in program[at + 11:at + 4 + size:8]) else (to, at + 4, size)


def looks_like_code(code):
    """Data can look like an upload command. In vector code many instruction pairs do nothing in one half."""
    idle = sum(low in (0x8000033C, 0x80000000) or up & 0x7FFFFFF == 0x2FF for low, up in struct.iter_unpack("<II", code))
    return idle > len(code) // 8 * .08


def modules(program):
    """Address in the vector unit and code of every module: upload commands that follow each other without a gap."""
    at = 4  # the code is aligned to 8 bytes, so its command lies 4 bytes before that
    while at < len(program):
        if program[at + 3] & 127 != 0x4A or not (part := upload(program, at)):
            at += 8
            continue
        start, code = part[0], b""
        while part and part[0] == start + len(code):
            code += program[part[1]:part[1] + part[2]]
            at = part[1] + part[2]
            while program[at:at + 4] == bytes(4) and at & 7 != 4:  # a command that does nothing, up to the next aligned place
                at += 4
            part = upload(program, at)
        at += (4 - at) % 8
        if looks_like_code(code):
            yield start, code


def starts(start, code):
    """The places of a module where a program can start."""
    found = {start}
    pairs = list(struct.iter_unpack("<II", code))
    for i, (low, up) in enumerate(pairs):
        jump = not up >> 31 and low >> 25 in JUMPS  # with bit 31 the lower half is a number
        if (jump or up >> 30 & 1) and (i + 2) * 8 < len(code):  # behind the instruction that still runs
            found.add(start + (i + 2) * 8)
            found.add(start + next((k for k in range(i + 2, len(pairs)) if pairs[k] != IDLE), i + 2) * 8)  # empty pairs, then the program?
        if not up >> 31 and low >> 25 == B:  # a loop: swapped routines come back to its start
            place = i + 1 + ((low & 0x7FF) ^ 0x400) - 0x400
            if 0 <= place < len(pairs):
                found.add(start + place * 8)
        if not up >> 31 and low >> 25 == IADDIU and not low >> 11 & 31:  # a number into a register: the place where a routine comes back?
            place = ((low >> 21 & 15) << 11 | low & 0x7FF) * 8
            if 0 < place - start - i * 8 <= AHEAD * 8 and place < start + len(code):
                found.add(place)
    return sorted(found)


def images(program):
    """Name and content of a file for each start: the code memory with the module in it, as the runner takes them from PS2_VU_PREPARE."""
    for number, (start, code) in enumerate(modules(program)):
        memory = bytearray(MEMORY)
        memory[start:start + len(code)] = code
        for place in starts(start, code):
            yield f"{number}_{place:04X}.bin", bytes(memory)
