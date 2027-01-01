-- Phase 8 QA tour Lua driver for TV Animation X: Unmei no Sentaku (SLPS-03459).
-- Uses verified RAM addresses from tools/debug/warp.lua and real menu flows so 1_PFM.B screens
-- (battle, pause, VS result, tutorial, battle loads) run in clean non-garbled display modes.
--
-- Usage:
--   python -X utf8 tools/skill.py emu.py ROM --out DIR --script tools/debug/tour_helper.lua --var "TOUR='...'" --frames N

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

local OVL_CUR   = 0x80020414
local G_BASE    = 0x80028508
local P1_CHAR   = 0x8002850A
local P2_CHAR_A = 0x8002852E
local G_MODE    = 0x80028552
local G_PHASE   = 0x80028554
local G_NEXT    = 0x80028556
local G_SIDE    = 0x80028559
local G_CLEARED = 0x8002855A
local G_ALL10   = 0x8002856C
local G_POINTS  = 0x80028570
local G_ASAVE   = 0x80028E64
local OPT_CFG   = 0x80028C60
local GAL_TBL   = 0x800289D0
local BTL_STATE = 0x800E560E
local MM_ST     = 0x800CA0C0
local MM_CUR    = 0x800CA0C4
local OPT_ST    = 0x800C9F78
local OPT_CUR   = 0x800C9F79
local GAL_ST    = 0x800C5F20
local MSG_COUNT = 0x800233F0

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

local B = PCSX.CONSTS.PAD.BUTTON
local KEYS2 = { cross = B.CROSS, circle = B.CIRCLE, up = B.UP, down = B.DOWN, left = B.LEFT, right = B.RIGHT, start = B.START }
local pad2 = PCSX.SIO0.slots[2].pads[1]
local p2_key, p2_left = nil, 0
local function press2(name, frames)
  if p2_key then pad2.clearOverride(p2_key) end
  p2_key = KEYS2[name]
  p2_left = frames or 6
  pad2.setOverride(p2_key)
end
local function tick_pad2()
  if p2_key then
    p2_left = p2_left - 1
    if p2_left <= 0 then pad2.clearOverride(p2_key); p2_key = nil end
  end
end

local started = false
local st = 0
local wait = 0
local idx = 0
local shot_n = 0

local function snap(label)
  shot_n = shot_n + 1
  local name = string.format("s%02d_%s.png", shot_n, label)
  L.shot(name)
  L.log("SHOT " .. name)
end

local TOURS = {
  -- 5 main menu modes (descriptions + titles) + Introduction guide select (Satsuki & Seiichiro)
  main_menu = {
    enter = function() switch_pfs(5) end,
    tick = function(n)
      if peek(OVL_CUR) ~= 0 or peek16(G_MODE) ~= 5 or peek16(G_PHASE) ~= 1 then return end
      if st == 0 and peek(MM_ST) == 2 then
        wait = n + 30; st = 1; idx = 0
      elseif st == 1 and n >= wait then
        poke16(MM_CUR, idx)
        wait = n + 20; st = 2
      elseif st == 2 and n >= wait then
        snap("mode_" .. idx)
        idx = idx + 1
        if idx < 5 then
          st = 1; wait = n + 5
        else
          poke16(MM_CUR, 0)
          wait = n + 15; st = 3
        end
      elseif st == 3 and n >= wait then
        L.press("circle", 6)
        wait = n + 45; st = 4
      elseif st == 4 and n >= wait then
        snap("guide_select")
        L.stop()
      end
    end,
  },

  -- Auto-save flow (empty card -> checking/create/saving, or existing card -> checking/saving)
  autosave = {
    enter = function()
      poke16(OPT_CFG + 0xE0, 1)
      poke16(G_ASAVE, 1)
      switch_pfs(1)
    end,
    tick = function(n)
      if st == 0 then wait = n + 120; st = 1; idx = 0 end
      if st == 1 and n >= wait then
        snap(string.format("asave_%02d", idx))
        idx = idx + 1
        if idx == 3 then L.press("circle", 8) end
        if idx >= 7 then L.stop() else wait = n + 70 end
      end
    end,
  },

  -- Option root + Game, Ctrl, Sound, Memory Card submenus
  option = {
    enter = function() switch_pfs(3) end,
    tick = function(n)
      if peek(OVL_CUR) ~= 0 or peek16(G_MODE) ~= 3 or peek16(G_PHASE) ~= 1 then return end
      if st == 0 and peek(OPT_ST) == 2 then
        wait = n + 30; st = 1
      elseif st == 1 and n >= wait then
        snap("option_root")
        idx = 0; st = 2; wait = n + 10
      elseif st == 2 and n >= wait and peek(OPT_ST) == 2 then
        poke(OPT_CUR, idx)
        L.press("circle", 6)
        st = 3; wait = n + 60
      elseif st == 3 and n >= wait then
        snap("option_sub_" .. idx)
        idx = idx + 1
        if idx >= 4 then
          L.stop()
        else
          L.press("cross", 6)
          st = 2; wait = n + 60
        end
      end
    end,
  },

  -- Memory card Save + Load dialogs (run once with empty card, once with stress_max.mcd)
  mcard_dialogs = {
    enter = function() switch_pfs(3) end,
    tick = function(n)
      if peek(OVL_CUR) ~= 0 or peek16(G_MODE) ~= 3 or peek16(G_PHASE) ~= 1 then return end
      local ost = peek(OPT_ST)
      if st == 0 and ost == 2 then
        wait = n + 25; st = 1
      elseif st == 1 and n >= wait then
        poke(OPT_CUR, 3); L.press("circle", 6); st = 2; wait = n + 50
      elseif st == 2 and n >= wait and ost == 0x28 then
        poke(0x800C9F7D, 0) -- SAVE
        L.press("circle", 6); st = 3; wait = n + 130
      elseif st == 3 and n >= wait then
        snap("save_prompt")
        L.press("circle", 8) -- YES
        st = 4; wait = n + 40
      elseif st == 4 and n >= wait then
        snap("save_progress")
        wait = n + 180; st = 5
      elseif st == 5 and n >= wait then
        snap("save_after")
        L.press("circle", 8)
        st = 6; wait = n + 80
      elseif st == 6 and n >= wait then
        if ost == 0x28 then
          poke(0x800C9F7D, 1) -- LOAD
          L.press("circle", 6); st = 7; wait = n + 130
        else
          L.press("circle", 8); wait = n + 60
        end
      elseif st == 7 and n >= wait then
        snap("load_prompt")
        L.press("circle", 8) -- YES
        st = 8; wait = n + 160
      elseif st == 8 and n >= wait then
        snap("load_after")
        L.stop()
      end
    end,
  },

  -- Battle Mode Character Select: all 11 fighters, Style Select (Beginner/Normal/Expert), Direct Key
  char_select = {
    enter = function()
      unlock_all_ram()
      switch_pfs(5)
    end,
    tick = function(n)
      if st == 0 and peek(OVL_CUR) == 0 and peek16(G_MODE) == 5 and peek16(G_PHASE) == 1 and peek(MM_ST) == 2 then
        wait = n + 20; st = 1
      elseif st == 1 and n >= wait then
        poke16(MM_CUR, 1); L.press("circle", 6); st = 2; wait = 0
      elseif st == 2 and peek(OVL_CUR) == 0 and peek16(G_MODE) == 2 and peek16(G_PHASE) == 1 and peek16(MSG_COUNT) > 0 then
        if wait == 0 then wait = n + 160 end
        if n >= wait then st = 3; idx = 0; wait = n end
      elseif st == 3 and n >= wait then
        snap(string.format("char_%02d", idx))
        idx = idx + 1
        if idx < 11 then
          L.press("right", 6); wait = n + 32
        else
          L.press("circle", 8); st = 4; wait = n + 85 -- -> Style Select
        end
      elseif st == 4 and n >= wait then
        snap("style_normal")
        L.press("up", 6); st = 5; wait = n + 35
      elseif st == 5 and n >= wait then
        snap("style_alt1")
        L.press("down", 6); st = 6; wait = n + 30
      elseif st == 6 and n >= wait then
        L.press("down", 6); st = 7; wait = n + 35
      elseif st == 7 and n >= wait then
        snap("style_alt2")
        L.press("up", 6); st = 8; wait = n + 30
      elseif st == 8 and n >= wait then
        L.press("circle", 8); st = 9; wait = n + 95 -- -> Direct Key
      elseif st == 9 and n >= wait then
        snap("direct_key")
        L.stop()
      end
    end,
  },

  -- VS Mode (VS COM): VS submenu, all 13 Stage Select screens, Handicap screen (HANDICAP fix)
  vs_stages = {
    enter = function()
      unlock_all_ram()
      switch_pfs(5)
    end,
    tick = function(n)
      if st == 0 and peek(OVL_CUR) == 0 and peek16(G_MODE) == 5 and peek16(G_PHASE) == 1 and peek(MM_ST) == 2 then
        wait = n + 20; st = 1
      elseif st == 1 and n >= wait then
        poke16(MM_CUR, 2); L.press("circle", 6); st = 2; wait = 0
      elseif st == 2 and peek(OVL_CUR) == 0 and peek16(G_MODE) == 2 and peek16(G_PHASE) == 1 and peek16(MSG_COUNT) > 0 then
        if wait == 0 then wait = n + 140 end
        if n >= wait then
          snap("vs_submenu")
          L.press("down", 6); st = 3; wait = n + 35 -- select VS COM
        end
      elseif st == 3 and n >= wait then
        L.press("circle", 8); st = 4; wait = n + 180 -- enter VS COM char select
      elseif st == 4 and n >= wait then
        snap("vs_p1_select")
        L.press("circle", 8); st = 5; wait = n + 85 -- P1 char -> Style
      elseif st == 5 and n >= wait then
        L.press("circle", 8); st = 6; wait = n + 95 -- P1 style -> L1 Direct Key
      elseif st == 6 and n >= wait then
        L.press("circle", 8); st = 7; wait = n + 75 -- P1 L1 -> L2 Direct Key
      elseif st == 7 and n >= wait then
        L.press("circle", 8); st = 8; wait = n + 100 -- P1 L2 -> P2 COM char select
      elseif st == 8 and n >= wait then
        L.press("circle", 8); st = 9; wait = n + 110 -- P2 COM char -> Handicap/Stage bar
      elseif st == 9 and n >= wait then
        snap("stage_00_handicap")
        idx = 1; st = 10; wait = n + 10
      elseif st == 10 and n >= wait then
        -- R1 (bit 0x0008 at 0x800AF11C) cycles STAGE 0..12
        L.press("r1", 6); st = 11; wait = n + 26
      elseif st == 11 and n >= wait then
        snap(string.format("stage_%02d", idx))
        idx = idx + 1
        if idx >= 13 then L.stop() else st = 10; wait = n + 5 end
      end
    end,
  },

  -- Clean Battle Flow via Main Menu -> Battle Mode (1P vs CPU): Battle Load, READY/GO, Live Battle, Pause, VS Result
  battle_flow = {
    enter = function()
      unlock_all_ram()
      switch_pfs(5)
    end,
    tick = function(n)
      if st == 0 and peek(OVL_CUR) == 0 and peek16(G_MODE) == 5 and peek16(G_PHASE) == 1 and peek(MM_ST) == 2 then
        wait = n + 20; st = 1
      elseif st == 1 and n >= wait then
        poke16(MM_CUR, 1); L.press("circle", 6); st = 2; wait = 0
      elseif st == 2 and peek(OVL_CUR) == 0 and peek16(G_MODE) == 2 and peek16(G_PHASE) == 1 and peek16(MSG_COUNT) > 0 then
        if wait == 0 then wait = n + 160 end
        if n >= wait then L.press("circle", 8); st = 3; wait = n + 90 end -- pick Kamui -> Style
      elseif st == 3 and n >= wait then
        L.press("circle", 8); st = 4; wait = n + 95 -- pick NORMAL -> L1 Direct Key
      elseif st == 4 and n >= wait then
        L.press("circle", 8); st = 5; wait = n + 75 -- L1 -> L2 Direct Key
      elseif st == 5 and n >= wait then
        L.press("circle", 8); st = 6; wait = 0 -- L2 -> Battle Load
      elseif st == 6 and peek(OVL_CUR) == 1 then
        if wait == 0 then wait = n + 120 end
        if n >= wait then snap("battle_load"); st = 7; wait = 0 end
      elseif st == 7 and peek(OVL_CUR) == 1 and peek16(BTL_STATE) == 2 then
        if wait == 0 then wait = n + 35 end
        if n >= wait then snap("battle_intro"); st = 8; wait = 0 end
      elseif st == 8 and peek(OVL_CUR) == 1 and peek16(BTL_STATE) == 3 then
        if wait == 0 then wait = n + 45 end
        if n >= wait then
          snap("battle_live")
          L.press("start", 6)
          st = 9; wait = n + 35
        end
      elseif st == 9 and n >= wait and peek16(BTL_STATE) == 4 then
        snap("battle_pause")
        L.press("start", 6)
        st = 10; wait = n + 35
      elseif st == 10 and n >= wait and peek16(BTL_STATE) == 3 then
        poke(0x800E55F8 + 0x0C, 2)
        poke(0x800E55F8 + 0x0D, 0)
        poke16(0x800E29D6, 0)
        poke16(BTL_STATE, 10)
        st = 11; wait = n + 100
      elseif st == 11 and n >= wait then
        snap("vs_result")
        L.stop()
      end
    end,
  },

  -- Clean Battle Load for arbitrary P1 (0..10) and P2 (0..10) via VS Mode (VS COM)
  battle_load_pair = {
    enter = function()
      unlock_all_ram()
      switch_pfs(5)
    end,
    tick = function(n)
      local p1 = P1 or 0
      local p2 = P2 or 5
      if st == 0 and peek(OVL_CUR) == 0 and peek16(G_MODE) == 5 and peek16(G_PHASE) == 1 and peek(MM_ST) == 2 then
        wait = n + 20; st = 1
      elseif st == 1 and n >= wait then
        poke16(MM_CUR, 2); L.press("circle", 6); st = 2; wait = 0
      elseif st == 2 and peek(OVL_CUR) == 0 and peek16(G_MODE) == 2 and peek16(G_PHASE) == 1 and peek16(MSG_COUNT) > 0 then
        if wait == 0 then wait = n + 140 end
        if n >= wait then L.press("down", 6); st = 3; wait = n + 35 end -- VS COM
      elseif st == 3 and n >= wait then
        L.press("circle", 8); st = 4; wait = n + 180; idx = 0
      elseif st == 4 and n >= wait then
        if idx < p1 then
          L.press("right", 6); idx = idx + 1; wait = n + 26
        else
          L.press("circle", 8); st = 5; wait = n + 85 -- P1 char -> Style
        end
      elseif st == 5 and n >= wait then
        L.press("circle", 8); st = 6; wait = n + 95 -- P1 style -> L1
      elseif st == 6 and n >= wait then
        L.press("circle", 8); st = 7; wait = n + 75 -- P1 L1 -> L2
      elseif st == 7 and n >= wait then
        L.press("circle", 8); st = 8; wait = n + 100; idx = 0 -- P1 L2 -> P2 COM char select
      elseif st == 8 and n >= wait then
        local steps = (p2 - 5) % 11
        if idx < steps then
          L.press("right", 6); idx = idx + 1; wait = n + 26
        else
          L.press("circle", 8); st = 9; wait = n + 110 -- P2 COM char -> 1P Handicap
        end
      elseif st == 9 and n >= wait then
        L.press("circle", 8); st = 10; wait = n + 90 -- 1P Handicap -> 2P Handicap
      elseif st == 10 and n >= wait then
        L.press("circle", 8); st = 11; wait = 0 -- 2P Handicap -> Battle Load
      elseif st == 11 and peek(OVL_CUR) == 1 then
        if wait == 0 then wait = n + 120 end
        if n >= wait then
          snap(string.format("load_%02d_vs_%02d", p1, p2))
          L.stop()
        end
      end
    end,
  },

  -- Clean Tutorial Flow via Main Menu (GUIDE=0 Satsuki, GUIDE=1 Seiichiro)
  tutorial_flow = {
    enter = function() switch_pfs(5) end,
    tick = function(n)
      local guide = GUIDE or 0
      if st == 0 and peek(OVL_CUR) == 0 and peek16(G_MODE) == 5 and peek16(G_PHASE) == 1 and peek(MM_ST) == 2 then
        wait = n + 20; st = 1
      elseif st == 1 and n >= wait then
        poke16(MM_CUR, 0); L.press("circle", 6); st = 2; wait = n + 50
      elseif st == 2 and n >= wait then
        if guide == 1 then
          L.press("down", 6); st = 3; wait = n + 30
        else
          st = 3; wait = n + 1
        end
      elseif st == 3 and n >= wait then
        L.press("circle", 6); st = 4; wait = n + 250
      elseif st == 4 and n >= wait then
        snap("tut_load")
        st = 5; wait = 0
      elseif st == 5 and not VOICES and peek(OVL_CUR) == 1 and peek16(G_MODE) == 0x12 then  -- VOICES=1: let it talk
        if wait == 0 then wait = n + 120 end
        if n >= wait then
          snap("tut_intro")
          st = 6; wait = n + 260
        end
      elseif st == 6 and n >= wait then
        snap("tut_lesson1")
        L.press("select", 8)
        st = 7; wait = n + 180
      elseif st == 7 and n >= wait then
        snap("tut_lesson2")
        st = 7.5
      elseif st == 7.5 and peek(0x800E3A88) == 1 then  -- before this START is ignored
        L.press("start", 8)
        st = 8; wait = n + 60
      elseif st == 8 and n >= wait then
        snap("tut_menu")
        L.press("down", 6)
        st = 9; wait = n + 30
      elseif st == 9 and n >= wait then
        L.press("circle", 6)  -- CONTENTS: the topic list, five titles at a time
        st = 10; wait = n + 60; idx = 0
      elseif st == 10 and n >= wait then
        snap(string.format("tut_topics_%d", idx))
        idx = idx + 1
        if idx == 16 then L.stop() end
        L.press("down", 6); wait = n + 40
      end
    end,
  },

  -- Gallery Hub: all 15 categories (row 1: 0..7, row 2: 8..14) + opened sub-view
  gallery_hub = {
    enter = function()
      unlock_all_ram()
      poke(G_BASE + 0x76, 0x63)
      switch_pfs(4)
    end,
    tick = function(n)
      if peek(OVL_CUR) ~= 0 or peek16(G_MODE) ~= 4 or peek16(G_PHASE) ~= 1 then return end
      local gst = peek16(GAL_ST)
      if st == 0 and gst == 1 then
        wait = n + 45; st = 1; idx = 0
      elseif st == 1 and n >= wait then
        snap(string.format("gal_cat_%02d", idx))
        idx = idx + 1
        if idx < 8 then
          L.press("right", 6); wait = n + 26
        elseif idx == 8 then
          L.press("down", 6); wait = n + 26 -- row 2 (starts on rightmost of row 2 or Kakyo)
        elseif idx < 15 then
          L.press("left", 6); wait = n + 26
        else
          -- Enter category sub-view (0_G002.D) and wait for full fade-in
          L.press("circle", 6); st = 2; wait = n + 240
        end
      elseif st == 2 and n >= wait and peek16(GAL_ST) == 3 then
        snap("gal_subview")
        L.stop()
      end
    end,
  },

  -- Gallery Command List for fighter CHAR (0..10), 1:1 full 640x480
  -- Hub layout: row 0 = 0..5 (Kamui, Subaru, Sorata, Arashi, Yuzuriha, Karen), row 1 = 6..10 (Fuma, Seishiro, Yuto, Nataku, Kusanagi)
  gallery_cmd = {
    enter = function()
      unlock_all_ram()
      poke(G_BASE + 0x76, 0x63)
      switch_pfs(4)
    end,
    tick = function(n)
      if peek(OVL_CUR) ~= 0 or peek16(G_MODE) ~= 4 or peek16(G_PHASE) ~= 1 then return end
      local gst = peek16(GAL_ST)
      local target = CHAR or 0
      local row = target >= 6 and 1 or 0
      local col = target >= 6 and (target - 6) or target
      if st == 0 and gst == 1 then
        wait = n + 45; st = 1; idx = 0
      elseif st == 1 and n >= wait then
        if row == 1 then
          L.press("down", 6); st = 2; wait = n + 26
        else
          st = 2; wait = n
        end
      elseif st == 2 and n >= wait then
        if idx < col then
          L.press("right", 6); idx = idx + 1; wait = n + 26
        else
          L.press("circle", 6); st = 3; wait = n + 220 -- enter category grid (full fade-in)
        end
      elseif st == 3 and n >= wait and peek16(GAL_ST) == 3 then
        L.press("circle", 6); st = 4; wait = n + 260 -- open slot 0 (Command List, full fade-in)
      elseif st == 4 and n >= wait then
        snap(string.format("cmd_%02d", target))
        L.stop()
      end
    end,
  },

  -- Staff Roll live rolling frames (start at +250 so CAST header is squarely visible at top)
  staff_roll = {
    enter = function()
      poke16(P1_CHAR, 0)
      poke(G_SIDE, 0)
      switch_pfs(8)
    end,
    tick = function(n)
      if peek(OVL_CUR) ~= 0 or peek16(G_MODE) ~= 8 or peek16(G_PHASE) ~= 1 then return end
      if st == 0 then wait = n + 250; st = 1; idx = 0 end
      if st == 1 and n >= wait then
        snap(string.format("roll_%02d", idx))
        idx = idx + 1
        if idx >= 4 then L.stop() else wait = n + 500 end
      end
    end,
  },

  -- Stress save cold boot: skip OP movie -> Title auto-loads --sav -> Gallery hub, grid, opened Command List, Char Select
  stress_menu = {
    enter = nil, -- boot normally through Title so auto-load reads the memory card!
    tick = function(n)
      if st == 0 and n == 2400 then
        L.press("start", 20); st = 1; wait = 3150
      elseif st == 1 and n >= wait then
        L.press("start", 12); st = 2; wait = n + 220
      elseif st == 2 and n >= wait and peek16(G_MODE) == 5 and peek(MM_ST) == 2 then
        poke16(MM_CUR, 3); L.press("circle", 6); st = 3; wait = n + 160
      elseif st == 3 and n >= wait and peek16(G_MODE) == 4 and peek16(GAL_ST) == 1 then
        snap("stress_gallery")
        L.press("circle", 6); st = 4; wait = n + 240
      elseif st == 4 and n >= wait and peek16(GAL_ST) == 3 then
        snap("stress_gallery_grid")
        L.press("circle", 6); st = 5; wait = n + 260 -- open No.01 COMMAND detail view
      elseif st == 5 and n >= wait then
        snap("stress_cmd_detail")
        L.press("cross", 8); st = 6; wait = n + 140
      elseif st == 6 and n >= wait and peek16(GAL_ST) == 3 then
        L.press("cross", 8); st = 7; wait = 0
      elseif st == 7 and peek16(GAL_ST) == 1 then
        if wait == 0 then wait = n + 40 end
        if n >= wait then L.press("cross", 8); st = 8; wait = n + 120 end
      elseif st == 8 and n >= wait and peek16(G_MODE) == 5 and peek(MM_ST) == 2 then
        poke16(MM_CUR, 1); L.press("circle", 6); st = 9; wait = 0
      elseif st == 9 and peek(OVL_CUR) == 0 and peek16(G_MODE) == 2 and peek16(G_PHASE) == 1 and peek16(MSG_COUNT) > 0 then
        if wait == 0 then wait = n + 160 end
        if n >= wait then
          snap("stress_char_select")
          L.stop()
        end
      end
    end,
  },
}

local tour = TOURS[TOUR]
if not tour then error("tour_helper.lua: unknown TOUR=" .. tostring(TOUR)) end

L.on_frame(function(n)
  tick_pad2()
  if not started then
    if tour.enter == nil then
      started = true
      L.log("TOUR_START " .. TOUR .. " frame " .. n)
    elseif peek(0x80010000) == 0x4D and peek(OVL_CUR) == 0 and peek16(G_MODE) == 0 and peek16(G_PHASE) == 1 and peek16(0x800C5DF0) >= 1 then
      tour.enter()
      started = true
      L.log("TOUR_WARP " .. TOUR .. " frame " .. n)
    end
  else
    tour.tick(n)
  end
end)
