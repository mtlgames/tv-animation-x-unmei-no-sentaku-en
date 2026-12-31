-- Shot each movie subtitle at its middle frame (after warp.lua; SCENE='ending_heaven'|'ending_earth').
-- The hook's payload sits at 0x801FC800 (asm/subs.asm).
local ffi = require("ffi")
local mem = PCSX.getMemPtr()
local function u16(a) local o = bit.band(a, 0x1fffff) return mem[o] + mem[o + 1] * 256 end
local state
local done = {}
L.on_frame(function(n)
  if not state then  -- the EXE is loaded after a while; {frame, record} sits just before the cue table
    for a = 0x801fc800, 0x801fd400, 4 do
      if u16(a + 8) == 0x8260 and u16(a) == 0 and u16(a + 4) == 0 then state = a break end
    end
    return
  end
  local frame, rec = u16(state), u16(state + 4)
  local c = state + 8
  local idx = {}
  while u16(c) ~= 0 do
    local r = u16(c)
    idx[r] = (idx[r] or 0) + 1
    if r == rec and not done[c] and frame >= math.floor((u16(c + 2) + u16(c + 4)) / 2) and frame < u16(c + 4) then
      done[c] = true
      L.shot(string.format("cue_%04d", u16(c + 2)))
      L.log(string.format("CUE %d..%d at frame %d", u16(c + 2), u16(c + 4), frame))
      if COVER then
        local movie = (r == 0x8260) and 1 or 2
        L.log(string.format("TEXT %05X", 0x50000 + movie * 0x100 + idx[r]))
      end
    end
    c = c + 8
  end
end)
