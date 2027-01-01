-- Log and shoot every spoken tutorial line's subtitle (after tour_helper.lua; TOUR='tutorial_flow', VOICES=1, GUIDE=0|1).
-- FROM=<lesson 0..12> jumps there after the introduction, STOP=<lesson> ends the run when that lesson starts.
-- COVER=1 logs the lines for textcover.py. Addresses: asm/voices.asm.
local mem = PCSX.getMemPtr()
local function u8(a) return mem[bit.band(a, 0x1fffff)] end
local function u16(a) return u8(a) + u8(a + 1) * 256 end
local function u32(a) return u16(a) + u16(a + 2) * 65536 end
local SHOWN, LINE, T_ROWS, ROWS = 0x80019f15, 0x80019f16, 24, 3
local PRIM, BUFFER = 0x8005182c, 0x80051820
local since, was, peak, jumped, last = 0, 0, 0, false, -1
L.on_frame(function(n)
  if u16(0x80028552) ~= 0x12 or u8(0x80020414) ~= 1 then return end
  local obj = u32(0x800e8638)
  local lesson = obj == 0 and 254 or u8(obj + 0x29c)
  if lesson ~= last then
    last = lesson
    L.log(string.format("LESSON %d at %d, object %x", lesson, n, obj))
    if STOP and jumped and lesson == STOP then L.stop() end
  end
  if FROM and not jumped and lesson == 0 and u8(obj + 0x29a) == 3 then
    mem[bit.band(obj + 0x29c, 0x1fffff)] = FROM
    jumped = true
  end
  local used = bit.band(u32(PRIM), 0x1fffff) - 0x116200 - u32(BUFFER) * 0xb400
  if used > peak then
    peak = used
    L.log(string.format("PACKETS %x of b400", peak))
  end
  local line = u8(SHOWN) == 1 and u16(LINE) or 0
  if line ~= was then
    if was ~= 0 then L.log(string.format("GONE %d after %d frames", (was - T_ROWS) / ROWS, n - since)) end
    since, was = n, line
  end
  if line ~= 0 and n == since + 12 then
    local i = (line - T_ROWS) / ROWS
    L.log(string.format("LINE %d lesson %d frame %d", i, lesson, n))
    if COVER then L.log(string.format("TEXT %05X", 0x60000 + i)) end
    L.shot(string.format("voice_%02d", i))
  elseif line ~= 0 and (n - since) % 60 == 0 then  -- labels that appear while the line is up
    L.shot(string.format("late_%02d_%03d", (line - T_ROWS) / ROWS, n - since))
  end
end)
