-- String viewer for TV Animation X: Unmei no Sentaku (PS1, SLPS-03459).
-- Renders any string id (or every string in a table) through the game's own renderer in one cold boot,
-- logging "TEXT <group>:<hex_id>" for textcover.py and writing one shot per page.
--
-- Usage:
--   0_C.MSG (64 move names, needs --debugger):
--     python -X utf8 tools/skill.py emu.py build/x_en.cue --out work/qa/view_c --debugger --script tools/debug/viewer.lua --var "VIEW='c_msg'" --frames 2600 --sheet
--   2_T.MSG (24 tutorial lines, needs --debugger):
--     python -X utf8 tools/skill.py emu.py build/x_en.cue --out work/qa/view_t --debugger --script tools/debug/viewer.lua --var "VIEW='t_msg'" --frames 3000 --sheet
--   Staff Roll (415 credit lines, no --debugger needed):
--     python -X utf8 tools/skill.py emu.py build/x_en.cue --out work/qa/view_sr --script tools/debug/viewer.lua --var "VIEW='staff'" --frames 2400 --sheet
--
-- Optional vars:
--   START_ID=0, END_ID=...   restrict id range (inclusive)
--   HOLD=6                   frames to show each page before shooting and advancing
--   LESSONS=1                t_msg: show the two prompts and 14 real lesson layouts,
--                            including the original PS1 icons. Requires --debugger.

local function peek(a) return PCSX.getMemPtr()[a % 0x200000] end
local function poke(a, v) PCSX.getMemPtr()[a % 0x200000] = v % 256 end
local function peek16(a) return peek(a) + peek(a + 1) * 256 end
local function poke16(a, v)
  v = v % 65536
  poke(a, v % 256)
  poke(a + 1, math.floor(v / 256))
end
local function peek32(a)
  return peek16(a) + peek16(a + 2) * 65536
end
local function poke32(a, v)
  poke16(a, v % 65536)
  poke16(a + 2, math.floor(v / 65536) % 65536)
end

local OVL_CUR   = 0x80020414
local OVL_NEXT  = 0x8002041C
local G_BASE    = 0x80028508
local G_HUMAN   = 0x80028550
local G_MODE    = 0x80028552
local G_PHASE   = 0x80028554
local G_NEXT    = 0x80028556
local G_CPUMASK = 0x8002855C
local G_STAGE   = 0x8002855E
local G_GUIDE   = 0x8002857C
local MM_ST     = 0x800CA0C0
local MM_CUR    = 0x800CA0C4
local MSG_COUNT = 0x800233F0
local MSG_HOOK  = 0x80019EA8  -- inside msg_draw, right after lhu $a2, 0x58($sp) loads string_id into $a2
local SR_BASE   = 0x800C6728  -- Staff Roll struct in 1_PFS.B

VIEW = VIEW or "c_msg"
HOLD = HOLD or 6

local warped = false
local ready_frame = nil
local saw_msg_draw = false
local page = 0
local page_start_frame = nil
local calls_this_frame = 0
local cur_batch = {}
local logged = {}
local pool = nil
local watched = false
if WATCH_MSG then
  L.on_exec(0x80019E48, function()
    pool = tonumber(PCSX.getRegisters().GPR.n.a0)
  end)
end

local function select_layout()
  if page == 1 then
    poke32(0x800DD574, COVER and 0x3404FFD3 or 0x3404FFB2)  -- topic x = -45 (EN centred) or -78 (original)
    poke32(0x800DD578, 0x3405FFCC)  -- y = -52
    poke32(0x800DD580, 0x24060001)
    PCSX.invalidateCache()
  elseif page == 2 then
    poke32(0x800DD57C, 0x0C037E7B)  -- jal 800df9ec
    poke32(0x800DD580, 0x02A02021)  -- move a0,s5
    PCSX.invalidateCache()
  end
end

if LESSONS then
  -- At the Tutorial Menu draw site, temporarily call the game's lesson
  -- renderer with the live tutorial object. No disc or state edits.
  L.on_exec(0x800DD574, function()
    if not ready_frame then return end
    local obj = PCSX.getRegisters().GPR.n.s5
    if page >= 2 then
      poke(obj + 0x29C, page - (page >= 8 and 3 or 2))
      poke(obj + 0x2A1, page == 8 and 1 or 0)
    end
  end)
end

local HEX_BASE = { C = 0x10000, T = 0x20000, S = 0x30000 }
local function log_text(prefix, id)
  local key = COVER and string.format("%05X", HEX_BASE[prefix] + id) or string.format("%s:%04X", prefix, id)
  if not logged[key] then
    logged[key] = true
    L.log("TEXT " .. key)
  end
end

if VIEW == "c_msg" or VIEW == "t_msg" then
  L.on_exec(MSG_HOOK, function()
    local count = peek16(MSG_COUNT)
    if count == 0 then return end
    if VIEW == "t_msg" and PCSX.getRegisters().GPR.n.a2 >= 24 then return end  -- a spoken line's row (asm/voices.asm)
    if VIEW == "t_msg" and not ready_frame and peek(OVL_CUR) == 1 then
      saw_msg_draw = true
      return
    end
    if not ready_frame then return end
    if LESSONS then
      log_text("T", PCSX.getRegisters().GPR.n.a2)
      return
    end
    calls_this_frame = calls_this_frame + 1
    local id = cur_batch[calls_this_frame]
    if id ~= nil and id < count then
      PCSX.getRegisters().GPR.n.a2 = id
      log_text(VIEW == "c_msg" and "C" or "T", id)
    end
  end)
end

local function enter_target()
  if VIEW == "c_msg" then
    -- Enter Battle Mode Character Select via Main Menu
    poke16(G_NEXT, 5)
    poke16(G_PHASE, 2)
  elseif VIEW == "t_msg" then
    if VIA_MENU then
      poke16(G_NEXT, 5)
      poke16(G_PHASE, 2)
    else
      -- Tutorial (Introduction): loads 2_T.MSG; pressing Start opens the Tutorial Menu which calls msg_draw every frame
      poke16(0x8002850A, 0)
      poke16(0x8002852E, 5)
      poke16(G_HUMAN, 3)
      poke16(G_MODE, 0x12)
      poke16(G_CPUMASK, 0)
      poke16(G_STAGE, 0)
      poke(G_GUIDE, 0)
      for idx = 0, 1 do
        local base = G_BASE + idx * 0x24
        poke16(base + 0x0E, 0); poke16(base + 0x12, 1); poke16(base + 0x14, 0); poke16(base + 0x1C, 3)
      end
      poke16(0x80055678, 3); poke16(0x8005567A, 0); poke16(0x8005567C, 0); poke16(0x8005567E, 0)
      poke(0x80028C46, 2); poke(0x80050792, 1)
      poke32(OVL_NEXT, 1)
    end
  elseif VIEW == "staff" then
    poke16(0x8002850A, 0)
    poke(0x80028559, 0)
    poke16(G_NEXT, 8)
    poke16(G_PHASE, 2)
  else
    error("viewer.lua: unknown VIEW=" .. tostring(VIEW))
  end
end

local function setup_staff_page(first_id, per_page, max_id)
  for i = 0, 414 do
    local slot = SR_BASE + i * 10
    poke16(slot + 0x0E, 0)
    poke16(slot + 0x12, 480)
  end
  poke32(SR_BASE + 8, 10)
  local last_id = math.min(max_id, first_id + per_page - 1)
  poke16(SR_BASE + 4, first_id)
  poke16(SR_BASE + 2, last_id + 1)
  local shown = 0
  for i = first_id, last_id do
    local slot = SR_BASE + i * 10
    poke16(slot + 0x0E, 1)
    poke16(slot + 0x10, 320)
    poke16(slot + 0x12, 36 + shown * 42)
    log_text("S", i)
    shown = shown + 1
  end
  return shown
end

local sub_step = 0
local c_step = 0

L.on_frame(function(n)
  calls_this_frame = 0
  if pool and not watched then
    local first = pool + (VIEW == "c_msg" and 0x3B6 or 0x1CC)
    L.on_write(first, pool + 0x7FF, function(addr)
      error(string.format("MSG tail overwritten at %08X", addr))
    end)
    watched = true
    L.log(string.format("WATCH_MSG %08X..%08X frame %d", first, pool + 0x7FF, n))
  end
  if not warped and peek(0x80010000) == 0x4D and peek(OVL_CUR) == 0 and peek16(G_MODE) == 0 and peek16(G_PHASE) == 1 and peek16(0x800C5DF0) >= 1 then
    enter_target()
    warped = true
    L.log("VIEW_WARP " .. VIEW .. " frame " .. n)
    return
  end
  if not warped then return end

  if VIEW == "c_msg" then
    if sub_step == 0 and peek(OVL_CUR) == 0 and peek16(G_MODE) == 5 and peek16(G_PHASE) == 1 and peek(MM_ST) == 2 then
      if c_step == 0 then c_step = n + 20 end
      if n >= c_step then
        poke16(MM_CUR, 1)
        L.press("circle", 6)
        sub_step = 1
        c_step = 0
      end
      return
    end
    if not ready_frame then
      if peek(OVL_CUR) == 0 and peek16(G_MODE) == 2 and peek16(G_PHASE) == 1 and peek16(MSG_COUNT) > 0 then
        -- Circle #1 selects Kamui -> Style Select (NORMAL/EXPERT/BEGINNER); Circle #2 selects NORMAL -> Direct Key / Move List (0_C.MSG)
        if sub_step == 1 then
          if c_step == 0 then c_step = n + 140 end
          if n >= c_step then
            L.press("circle", 8)
            sub_step = 2
            c_step = n + 70
          end
        elseif sub_step == 2 and n >= c_step then
          L.press("circle", 8)
          sub_step = 3
          c_step = n + 90
        elseif sub_step == 3 and n >= c_step then
          ready_frame = n
          page_start_frame = n
          L.log("VIEW_READY c_msg count=" .. peek16(MSG_COUNT) .. " frame " .. n)
        end
      end
      return
    end
    local total = peek16(MSG_COUNT)
    local lo = START_ID or 0
    local hi = math.min(END_ID or (total - 1), total - 1)
    local per_page = 7  -- Direct Key panel shows 7 move rows (calls 1..7) plus 1 header (call 8)
    local base = lo + page * per_page
    if base > hi then
      L.log("VIEW_DONE c_msg")
      L.stop()
      return
    end
    cur_batch = {}
    for k = 1, per_page do
      local id = base + k - 1
      if id <= hi then cur_batch[k] = id end
    end
    if n - page_start_frame >= HOLD then
      L.shot(string.format("c_%03d_%03d.png", base, math.min(hi, base + per_page - 1)))
      page = page + 1
      page_start_frame = n
    end

  elseif VIEW == "t_msg" then
    if VIA_MENU and sub_step < 2 then
      if sub_step == 0 and peek(OVL_CUR) == 0 and peek16(G_MODE) == 5 and peek16(G_PHASE) == 1 and peek(MM_ST) == 2 then
        if c_step == 0 then c_step = n + 20 end
        if n >= c_step then
          poke16(MM_CUR, 0)
          L.press("circle", 6)
          sub_step = 1
          c_step = n + 90
        end
      elseif sub_step == 1 and n >= c_step then
        L.press("circle", 6)
        sub_step = 2
        c_step = 0
      end
      return
    end
    if not ready_frame then
      if peek(OVL_CUR) == 1 and peek16(G_MODE) == 0x12 and peek16(MSG_COUNT) > 0 then
        if saw_msg_draw then
          if sub_step < 3 then sub_step = n + 10 end
          if n >= sub_step then
            ready_frame = n
            page_start_frame = n
            L.log("VIEW_READY t_msg count=" .. peek16(MSG_COUNT) .. " frame " .. n)
          end
        elseif peek(0x800E3A88) == 1 and n >= c_step then
          L.press("start", 8)
          c_step = n + 120
        end
      end
      return
    end
    local lo = START_ID or 0
    local hi = math.min(END_ID or 23, 23)  -- the rest are spoken lines, shot by voice_log.lua
    if LESSONS then hi = 15 end
    local id = lo + page
    if id > hi then
      L.log("VIEW_DONE t_msg")
      L.stop()
      return
    end
    cur_batch = { id, id, id, id }
    if n - page_start_frame >= HOLD then
      L.shot(string.format("t_%03d.png", id))
      page = page + 1
      if LESSONS then select_layout() end
      page_start_frame = n
    end

  elseif VIEW == "staff" then
    if not ready_frame then
      if peek(OVL_CUR) == 0 and peek16(G_MODE) == 8 and peek16(G_PHASE) == 1 then
        if c_step == 0 then c_step = n + 90 end
        if n >= c_step then
          ready_frame = n
          page_start_frame = n
          L.log("VIEW_READY staff count=415 frame " .. n)
        end
      end
      return
    end
    local lo = START_ID or 0
    local hi = math.min(END_ID or 414, 414)
    local per_page = 10
    local base = lo + page * per_page
    if base > hi then
      L.log("VIEW_DONE staff")
      L.stop()
      return
    end
    setup_staff_page(base, per_page, hi)
    if n - page_start_frame >= HOLD then
      L.shot(string.format("sr_%03d_%03d.png", base, math.min(hi, base + per_page - 1)))
      page = page + 1
      page_start_frame = n
    end
  end
end)
