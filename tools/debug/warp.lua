-- Debug warp for TV Animation X: Unmei no Sentaku (PS1, SLPS-03459).
-- Boots cold, waits for 1_PFS.B BUMPER tick (EXE loaded, ovl=0, mode=0, phase=1, b_st>=1), writes RAM for SCENE and triggers the mode/overlay switch.
--
--   python -X utf8 tools/skill.py emu.py build/x_en.cue --out work/qa/warp --script tools/debug/warp.lua --var "SCENE='main_menu'" --frames 1800 --sheet
--
-- Optional vars:
--   GOD=1          pin P1 HP at 100 in battle (0x800E6352)
--   FAST=1         unlock all 11 fighters, alternate costumes, Dream stages, 99999 gallery points, all gallery items
--   CHAR=0..10     override P1 character id (default per scene)
--   P2_CHAR=0..10  override P2 character id (default 5 = Fuma)
--   STAGE=0..11    override battle stage id (default 0)
--   CONFIRM_SAVE=1 in option_mcard_save, also press circle on YES to actually write memcard1.mcd
--
-- Compatible with scene_states.py regen (SCENE_FLAG / SCENE_VAL -> SCENE_OK / SCENE_FAIL) and --sav-cases (no SCENE).

local function peek(a) return PCSX.getMemPtr()[a % 0x200000] end
local function poke(a, v) PCSX.getMemPtr()[a % 0x200000] = v % 256 end
local function peek16(a) return peek(a) + peek(a + 1) * 256 end
local function poke16(a, v)
  v = v % 65536
  poke(a, v % 256)
  poke(a + 1, math.floor(v / 256))
end
local function poke32(a, v)
  poke16(a, v % 65536)
  poke16(a + 2, math.floor(v / 65536) % 65536)
end

-- Key verified RAM addresses (docs/re/disc.md, tools/debug/save_layout.md):
local OVL_CUR   = 0x80020414  -- u32: 0 = 1_PFS.B, 1 = 1_PFM.B
local OVL_NEXT  = 0x8002041C  -- u32: requested overlay
local G_BASE    = 0x80028508  -- global session struct (0x80023D64)
local P1_CHAR   = 0x8002850A  -- u16: P1 char id (0..10)
local P2_CHAR_A = 0x8002852E  -- u16: P2 char id (0..10)
local G_HUMAN   = 0x80028550  -- u16 (+0x48): 1=1P human, 3=2P human
local G_MODE    = 0x80028552  -- s16 (+0x4A): 1_PFS.B mode (0..12) or 1_PFM.B mode (2=battle, 5=vs, 0x12=tutorial)
local G_PHASE   = 0x80028554  -- u16 (+0x4C): 1_PFS.B phase (0=init, 1=tick, 2=exit)
local G_NEXT    = 0x80028556  -- u16 (+0x4E): 1_PFS.B next mode
local G_SUBMODE = 0x80028558  -- u8  (+0x50): 1=Battle, 2=VS
local G_SIDE    = 0x80028559  -- u8  (+0x51): active player side (0=P1, 1=P2)
local G_CLEARED = 0x8002855A  -- u16 (+0x52): cleared fighters bitmask (0..10)
local G_CPUMASK = 0x8002855C  -- u16 (+0x54): bit0=P1 CPU, bit1=P2 CPU
local G_STAGE   = 0x8002855E  -- u16 (+0x56): stage id (0..11)
local G_ALL10   = 0x8002856C  -- u32 (+0x64): all-10-cleared unlock (Kakyo + Dream stages)
local G_POINTS  = 0x80028570  -- u32 (+0x68): gallery points
local G_GUIDE   = 0x8002857C  -- u8  (+0x74): tutorial guide (0=Satsuki, 1=Seiichiro)
local G_ASAVE   = 0x80028E64  -- s16 (-0x719C): nonzero triggers ASAVE on TITLE
local OPT_CFG   = 0x80028C60  -- options/progress struct (0x80023D14): +0xE0 autosave, +0xE2 heaven end, +0xE4 earth end
local GAL_TBL   = 0x800289D0  -- gallery unlock table (0x80023DA0, 0x258 bytes: 0/2->1 unlocks)

local BTL_STATE = 0x800E560E  -- s16 in 1_PFM.B: 0=load, 2=intro, 3=fighting, 4=pause, 10=VS result, 14=continue
local P1_HP     = 0x800E6352  -- s8 in 1_PFM.B: P1 real HP (0..100)
local MM_ST     = 0x800CA0C0  -- u8 in 1_PFS.B MODE SELECT: 2=interactive
local MM_CUR    = 0x800CA0C4  -- u16 in 1_PFS.B MODE SELECT: 0=intro, 1=battle, 2=vs, 3=gallery, 4=option
local OPT_ST    = 0x800C9F78  -- u8 in 1_PFS.B OPTION: 2=main menu, 0x14=game, 0x0A=ctrl, 0x1E=sound, 0x28=mcard
local OPT_CUR   = 0x800C9F79  -- u8 in 1_PFS.B OPTION: main cursor (0..4)
local GAL_ST    = 0x800C5F20  -- u16 in 1_PFS.B GALLERY: 1=hub, 3=category grid
local END_ST    = 0x800C64B8  -- u16 in 1_PFS.B ENDING: 0=still, 0x15=movie trigger

local function unlock_all_ram()
  poke16(G_CLEARED, 0x07FF)
  poke(0x80028566, 1); poke(0x80028567, 1); poke(0x80028568, 1); poke(0x80028569, 1)
  poke32(G_ALL10, 1)
  poke32(G_POINTS, 99999)
  for i = 0, 0x257 do
    local v = peek(GAL_TBL + i)
    if v == 0 or v == 2 then poke(GAL_TBL + i, 1) end
  end
end

local function switch_pfs(mode)
  poke16(G_NEXT, mode)
  poke16(G_PHASE, 2)
end

local function setup_pfm(battle_mode, human_mask, cpu_mask, p1, p2, stage, guide)
  -- Mirrors 1_PFS.B 0x800A34F0 / 0x800B94A0 before switching overlay to 1_PFM.B
  poke16(P1_CHAR, CHAR or p1 or 0)
  poke16(P2_CHAR_A, P2_CHAR or p2 or 5)
  poke16(G_HUMAN, human_mask)
  poke16(G_MODE, battle_mode)
  poke16(G_CPUMASK, cpu_mask)
  poke16(G_STAGE, STAGE or stage or 0)
  poke(G_SIDE, 0)
  if guide ~= nil then poke(G_GUIDE, guide) end
  for idx = 0, 1 do
    local base = G_BASE + idx * 0x24
    poke16(base + 0x0E, 0)
    poke16(base + 0x12, 1)
    poke16(base + 0x14, 0)
    poke16(base + 0x1C, 3)
  end
  poke16(0x80055678, human_mask)
  poke16(0x8005567A, cpu_mask)
  poke16(0x8005567C, 0)
  poke16(0x8005567E, 0)
  poke(0x80028C46, 2)
  poke(0x80050792, 1)
  poke32(OVL_NEXT, 1)
end

local step_state = 0
local step_wait = 0

local SCENES = {
  title = {
    enter = function()
      poke16(G_ASAVE, 0)
      switch_pfs(1)
    end,
  },
  autosave = {
    enter = function()
      poke16(OPT_CFG + 0xE0, 1)  -- enable Auto-Save option so TITLE invokes 0_ASAVE.D
      poke16(G_ASAVE, 1)
      switch_pfs(1)
    end,
  },
  main_menu = {
    enter = function()
      switch_pfs(5)
    end,
  },
  char_select = {
    enter = function()
      -- Enter Battle Mode Character Select via Main Menu so all 1_PFS.B globals initialize identically to gameplay
      poke32(G_ALL10, 1)
      switch_pfs(5)
    end,
    tick = function(n)
      if peek(OVL_CUR) == 0 and peek16(G_MODE) == 5 and peek16(G_PHASE) == 1 and peek(MM_ST) == 2 and step_state == 0 then
        if step_wait == 0 then step_wait = n + 20 end
        if n >= step_wait then
          poke16(MM_CUR, 1)  -- 1 = Battle Mode
          L.press("circle", 6)
          step_state = 1
        end
      end
    end,
  },
  char_moves = {
    enter = function()
      poke32(G_ALL10, 1)
      switch_pfs(5)
    end,
    tick = function(n)
      if peek(OVL_CUR) == 0 and peek16(G_MODE) == 5 and peek16(G_PHASE) == 1 and peek(MM_ST) == 2 and step_state == 0 then
        if step_wait == 0 then step_wait = n + 20 end
        if n >= step_wait then
          poke16(MM_CUR, 1)
          L.press("circle", 6)
          step_state = 1
          step_wait = 0
        end
      elseif peek(OVL_CUR) == 0 and peek16(G_MODE) == 2 and peek16(G_PHASE) == 1 then
        if step_state == 1 then
          if step_wait == 0 then step_wait = n + 140 end
          if n >= step_wait then
            L.press("circle", 8)  -- confirm fighter -> Style Select
            step_state = 2
            step_wait = n + 70
          end
        elseif step_state == 2 and n >= step_wait then
          L.press("circle", 8)    -- confirm NORMAL -> Direct Key / Move List (0_C.MSG)
          step_state = 3
        end
      end
    end,
  },
  vs_select = {
    enter = function()
      poke32(G_ALL10, 1)
      switch_pfs(5)
    end,
    tick = function(n)
      if peek(OVL_CUR) == 0 and peek16(G_MODE) == 5 and peek16(G_PHASE) == 1 and peek(MM_ST) == 2 and step_state == 0 then
        if step_wait == 0 then step_wait = n + 20 end
        if n >= step_wait then
          poke16(MM_CUR, 2)  -- 2 = VS Mode
          L.press("circle", 6)
          step_state = 1
        end
      end
    end,
  },
  battle_load = {
    enter = function()
      setup_pfm(5, 1, 2, 0, 5, 0, nil)
    end,
  },
  battle = {
    enter = function()
      setup_pfm(5, 1, 2, 0, 5, 0, nil)
    end,
  },
  pause = {
    enter = function()
      setup_pfm(5, 1, 2, 0, 5, 0, nil)
    end,
    tick = function(n)
      if peek(OVL_CUR) == 1 and peek16(BTL_STATE) == 3 and step_state == 0 then
        if step_wait == 0 then step_wait = n + 20 end
        if n >= step_wait then
          L.press("start", 6)
          step_state = 1
        end
      end
    end,
  },
  vs_result = {
    enter = function()
      setup_pfm(5, 1, 2, 0, 5, 0, nil)
    end,
    tick = function(n)
      if peek(OVL_CUR) == 1 and peek16(BTL_STATE) == 3 and step_state == 0 then
        if step_wait == 0 then step_wait = n + 15 end
        if n >= step_wait then
          -- Set P1 win count and transition battle substate to 10 (VS Result, 2_RESLT.D)
          poke(0x800E55F8 + 0x0C, 2)
          poke(0x800E55F8 + 0x0D, 0)
          poke16(0x800E29D6, 0)
          poke16(BTL_STATE, 10)
          step_state = 1
        end
      end
    end,
  },
  tutorial_satsuki = {
    enter = function()
      setup_pfm(0x12, 3, 0, 0, 5, 0, 0)
    end,
  },
  tutorial_seiichiro = {
    enter = function()
      setup_pfm(0x12, 3, 0, 0, 5, 0, 1)
    end,
  },
  tutorial_menu = {
    enter = function()
      setup_pfm(0x12, 3, 0, 0, 5, 0, 0)
    end,
    tick = function(n)
      if peek(OVL_CUR) == 1 and peek16(G_MODE) == 0x12 then
        if peek(0x800E3A88) == 1 and n >= step_wait then
          L.press("start", 8)
          step_wait = n + 40
        end
      end
    end,
  },
  clear_heaven = {
    enter = function()
      poke16(P1_CHAR, CHAR or 0)
      poke(G_SIDE, 0)
      poke16(G_CLEARED, 0x001F)
      switch_pfs(10)
    end,
  },
  clear_earth = {
    enter = function()
      poke16(P1_CHAR, CHAR or 5)
      poke(G_SIDE, 0)
      poke16(G_CLEARED, 0x03E0)
      switch_pfs(10)
    end,
  },
  ending_still = {
    enter = function()
      poke16(P1_CHAR, CHAR or 0)
      poke(G_SIDE, 0)
      poke16(G_CLEARED, 0x0001)
      poke16(OPT_CFG + 0xE6, 0)
      switch_pfs(7)
    end,
  },
  ending_heaven = {
    enter = function()
      poke16(P1_CHAR, CHAR or 0)
      poke(G_SIDE, 0)
      poke16(G_CLEARED, 0x001F)
      poke16(OPT_CFG + 0xE2, 0)
      poke16(OPT_CFG + 0xE6, 0)
      switch_pfs(7)
    end,
    tick = function(n)
      if peek(OVL_CUR) == 0 and peek16(G_MODE) == 7 and peek16(G_PHASE) == 1 and step_state == 0 then
        if step_wait == 0 then step_wait = n + 30 end
        if n >= step_wait then
          poke16(END_ST, 0x15)
          step_state = 1
        end
      end
    end,
  },
  ending_earth = {
    enter = function()
      poke16(P1_CHAR, CHAR or 5)
      poke(G_SIDE, 0)
      poke16(G_CLEARED, 0x03E0)
      poke16(OPT_CFG + 0xE4, 0)
      poke16(OPT_CFG + 0xE6, 0)
      switch_pfs(7)
    end,
    tick = function(n)
      if peek(OVL_CUR) == 0 and peek16(G_MODE) == 7 and peek16(G_PHASE) == 1 and step_state == 0 then
        if step_wait == 0 then step_wait = n + 30 end
        if n >= step_wait then
          poke16(END_ST, 0x15)
          step_state = 1
        end
      end
    end,
  },
  staff_roll = {
    enter = function()
      poke16(P1_CHAR, CHAR or 0)
      poke(G_SIDE, 0)
      switch_pfs(8)
    end,
  },
  gallery = {
    enter = function()
      unlock_all_ram()
      poke(G_BASE + 0x76, 0x63)
      switch_pfs(4)
    end,
  },
  gallery_cmd = {
    enter = function()
      unlock_all_ram()
      poke(G_BASE + 0x76, 0x63)
      switch_pfs(4)
    end,
    tick = function(n)
      if peek(OVL_CUR) == 0 and peek16(G_MODE) == 4 and peek16(G_PHASE) == 1 then
        local st = peek16(GAL_ST)
        if st == 1 and step_state == 0 then
          L.press("circle", 6)
          step_state = 1
        elseif st == 3 and step_state == 1 then
          if step_wait == 0 then step_wait = n + 20 end
          if n >= step_wait then
            L.press("circle", 6)
            step_state = 2
          end
        end
      end
    end,
  },
  option = {
    enter = function()
      switch_pfs(3)
    end,
  },
  option_game = {
    enter = function()
      switch_pfs(3)
    end,
    tick = function(n)
      if peek(OVL_CUR) == 0 and peek16(G_MODE) == 3 and peek16(G_PHASE) == 1 and peek(OPT_ST) == 2 and step_state == 0 then
        if step_wait == 0 then step_wait = n + 20 end
        if n >= step_wait then
          poke(OPT_CUR, 0)
          L.press("circle", 6)
          step_state = 1
        end
      end
    end,
  },
  option_ctrl = {
    enter = function()
      switch_pfs(3)
    end,
    tick = function(n)
      if peek(OVL_CUR) == 0 and peek16(G_MODE) == 3 and peek16(G_PHASE) == 1 and peek(OPT_ST) == 2 and step_state == 0 then
        if step_wait == 0 then step_wait = n + 20 end
        if n >= step_wait then
          poke(OPT_CUR, 1)
          L.press("circle", 6)
          step_state = 1
        end
      end
    end,
  },
  option_sound = {
    enter = function()
      switch_pfs(3)
    end,
    tick = function(n)
      if peek(OVL_CUR) == 0 and peek16(G_MODE) == 3 and peek16(G_PHASE) == 1 and peek(OPT_ST) == 2 and step_state == 0 then
        if step_wait == 0 then step_wait = n + 20 end
        if n >= step_wait then
          poke(OPT_CUR, 2)
          L.press("circle", 6)
          step_state = 1
        end
      end
    end,
  },
  option_mcard = {
    enter = function()
      switch_pfs(3)
    end,
    tick = function(n)
      if peek(OVL_CUR) == 0 and peek16(G_MODE) == 3 and peek16(G_PHASE) == 1 and peek(OPT_ST) == 2 and step_state == 0 then
        if step_wait == 0 then step_wait = n + 20 end
        if n >= step_wait then
          poke(OPT_CUR, 3)
          L.press("circle", 6)
          step_state = 1
        end
      end
    end,
  },
  option_mcard_save = {
    enter = function()
      switch_pfs(3)
    end,
    tick = function(n)
      if peek(OVL_CUR) == 0 and peek16(G_MODE) == 3 and peek16(G_PHASE) == 1 then
        local st = peek(OPT_ST)
        if st == 2 and step_state == 0 then
          if step_wait == 0 then step_wait = n + 20 end
          if n >= step_wait then
            poke(OPT_CUR, 3)
            L.press("circle", 6)
            step_state = 1
            step_wait = 0
          end
        elseif st == 0x28 and step_state == 1 then
          if step_wait == 0 then step_wait = n + 30 end
          if n >= step_wait then
            poke(0x800C9F7D, 0) -- cursor 0 = SAVE
            L.press("circle", 6)
            step_state = 2
            step_wait = 0
          end
        elseif CONFIRM_SAVE and st == 0x2A and step_state == 2 then
          if step_wait == 0 then step_wait = n + 120 end
          if n >= step_wait then
            L.press("circle", 8) -- confirm YES to write memcard1.mcd
            step_state = 3
          end
        end
      end
    end,
  },
}

local function cheats()
  if FAST then
    unlock_all_ram()
  end
  if GOD and peek(OVL_CUR) == 1 then
    if peek16(BTL_STATE) == 3 then
      poke(P1_HP, 100)
    end
  end
end

local warped = SCENE == nil or SCENE == ""
if not warped and not SCENES[SCENE] then
  error("warp.lua: no scene " .. tostring(SCENE))
end

local last
L.on_frame(function(n)
  cheats()
  if not warped and peek(0x80010000) == 0x4D and peek(OVL_CUR) == 0 and peek16(G_MODE) == 0 and peek16(G_PHASE) == 1 and peek16(0x800C5DF0) >= 1 then
    SCENES[SCENE].enter()
    warped = true
    L.log("WARP " .. SCENE .. " frame " .. n)
  elseif warped and SCENE and SCENE ~= "" and SCENES[SCENE].tick then
    SCENES[SCENE].tick(n)
  end
  if SCENE_FLAG then
    local ok = warped and peek(SCENE_FLAG) == SCENE_VAL
    if ok ~= last then
      L.log((ok and "SCENE_OK " or "SCENE_FAIL ") .. (SCENE or "-") .. " frame " .. n)
      last = ok
    end
  end
end)
