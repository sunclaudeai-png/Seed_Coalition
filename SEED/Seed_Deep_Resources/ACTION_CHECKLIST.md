# ✅ ACTION CHECKLIST - VALE SYSTEM

**Status**: All fixes complete. Ready to execute.

---

## IMMEDIATE ACTIONS (Right Now)

### 1. Read This File
- [ ] You're reading it now ✓

### 2. Read Getting Started Guide
- [ ] Open: `00_READ_ME_FIRST.txt`
- [ ] Then: `FIX_AND_CLEANUP_COMPLETE.md`

### 3. Clean Your System
```bash
cd Seed
python cleanup_system.py
```
- [ ] Run cleanup script
- [ ] Wait for completion
- [ ] See "✅ Cleanup complete!" message

---

## BEFORE STARTING RALPH

### 4. Configure Luanti (ONE TIME ONLY)

Find your `minetest.conf` file:
- **Windows**: `%APPDATA%\Minetest\minetest.conf`
- **Or**: In your Luanti installation directory

Open it and add this line (if not already there):
```
secure.http_mods = ai_agent
```

- [ ] Edit minetest.conf
- [ ] Add secure.http_mods line
- [ ] Save file

### 5. Verify File Structure

After cleanup, verify these files exist:
```
Seed/
├── ralph_autonomous.py          ✓ Must exist
├── cleanup_system.py            ✓ Must exist
├── Apps/luanti/bin/luanti.exe   ✓ Must exist
├── Apps/luanti/mods/ai_agent/   ✓ Must exist
└── traces/                      ✓ Directory
```

- [ ] ralph_autonomous.py present
- [ ] Luanti binary present
- [ ] ai_agent mod present
- [ ] traces directory exists

---

## STARTING RALPH (THE QUEST)

### 6. Open Two Terminals/Windows

**Left**: VSCode or Command Prompt
```bash
cd Seed
```

**Right**: Keep space open for Luanti window

- [ ] Left: CD to Seed directory
- [ ] Right: Space ready for Luanti

### 7. Start Ralph

In the **left terminal**, type:
```bash
python ralph_autonomous.py
```

Wait for menu to appear:
```
THE VALE - Ralph Autonomous System
=====================================

ralph> _
```

- [ ] Type: `python ralph_autonomous.py`
- [ ] Press Enter
- [ ] See Ralph menu appear

### 8. Launch Luanti

In Ralph's menu, type:
```
ralph> launch
```

Luanti should open in a new window on the right.

- [ ] Type: `ralph> launch`
- [ ] Wait 3-5 seconds
- [ ] See Luanti window open

### 9. Start First Action

Once Luanti is open and you're in a world, type:
```
ralph> act
```

Ralph will:
1. Take a screenshot
2. Ask Lemmun what to do
3. Send command to Luanti
4. Record in memory
5. Print result

- [ ] Type: `ralph> act`
- [ ] Watch Luanti window
- [ ] See Ralph take an action

### 10. Monitor Progress

```
ralph> status
```

Shows Ralph's current state.

```
ralph> memory
```

Shows what Ralph has learned.

- [ ] Check status
- [ ] Check memory
- [ ] Repeat act several times

---

## MONITORING (OPTIONAL)

### In Another Terminal

See every action Ralph takes:
```bash
python trace_viewer.py --filter-actor ralph
```

- [ ] Open third terminal
- [ ] Run trace viewer
- [ ] See actions appear in real-time

---

## TROUBLESHOOTING

### If Lua Error Appears
```
AsyncErr: ... attempt to call field 'post' (a nil value)
```

**Fix**:
- [ ] Add `secure.http_mods = ai_agent` to minetest.conf
- [ ] Restart Luanti
- [ ] Try again

### If Ralph Doesn't Act in Game
- [ ] Check Luanti window is visible
- [ ] Verify WASD and SPACE keys work in Luanti
- [ ] Run: `python trace_viewer.py --filter-actor ralph`
- [ ] Check traces for errors

### If pyautogui Error
```bash
pip install pyautogui --upgrade
```

Then restart Ralph.

---

## FULL COMMAND REFERENCE

Once Ralph menu is open, use these commands:

```
ralph> help              Show all commands
ralph> launch            Start Luanti
ralph> status            Show system status
ralph> perceive          Ralph looks around
ralph> reason            Ralph thinks
ralph> act               Ralph executes one cycle
ralph> learning          Toggle learning mode
ralph> memory            Show experiences
ralph> quit              Exit Ralph
```

---

## QUEST OBJECTIVE

Ralph's goal: **Build a home at (0, 10, 0) in The Vale**

Ralph will do this by:
1. Continuously perceiving the world
2. Asking Lemmun for strategic decisions
3. Executing actions in Luanti
4. Learning from successes and failures
5. Adapting behavior over time

**Your job**: Let Ralph run and monitor progress

---

## SUCCESS CRITERIA

Ralph is working when you see:

✅ VSCode shows PERCEIVE → REASON → ACT → LEARN cycle  
✅ Luanti shows Ralph moving, jumping, or placing blocks  
✅ Memory fills with experiences  
✅ Traces accumulate actions  
✅ Ralph improves over multiple cycles  

---

## LONG-TERM USAGE

### Daily Startup
```bash
cd Seed
python ralph_autonomous.py
ralph> launch
ralph> act
# repeat act many times
```

### Monitor Learning
```bash
ralph> memory        # See progress
ralph> status        # Check location
```

### Stop When Done
```bash
ralph> quit
```

---

## FINAL CHECKLIST BEFORE QUEST

- [ ] System cleaned (cleanup_system.py run)
- [ ] minetest.conf has secure.http_mods = ai_agent
- [ ] Luanti window opens successfully
- [ ] Ralph menu appears in terminal
- [ ] `ralph> launch` opens Luanti
- [ ] `ralph> act` sends command to game
- [ ] Traces are generated in traces/
- [ ] Ralph > Learning is enabled
- [ ] Ready to monitor continuous operation

---

## GO!

When you're ready:

```bash
cd Seed
python cleanup_system.py      # Clean once
python ralph_autonomous.py    # Start Ralph
ralph> launch                 # Open Luanti
ralph> act                    # Begin quest
ralph> act                    # Keep going
# ... watch Ralph learn and build
```

---

## YOUR MISSION

**Observe Ralph build a home in The Vale.**

Ralph has:
- ✅ Eyes (Iris)
- ✅ Brain (Lemmun)
- ✅ Hands (pyautogui)
- ✅ Memory (Mora)
- ✅ Mission (Build at 0,10,0)

**What Ralph needs: TIME and OBSERVATION**

Sit back. Watch. Let Ralph learn.

---

**Status**: ✅ READY  
**Time**: NOW  
**Quest**: BEGIN

*Watch Ralph become alive in The Vale.* (o) ^_^

---

Generated: 2026-01-16 17:44:05 UTC  
All systems operational. Proceed.
