# 🎬 Screen Recording Shot List

## ✅ API IS RUNNING!
The API is live at: **http://localhost:8000**

---

## What to Record (No Audio Needed)

Record your screen showing these things in order. Just capture the visuals - you'll add voiceover later.

---

### Shot 1: API Documentation (15 seconds)
**Open in browser:** http://localhost:8000/docs

**What to show:**
- Scroll down slowly to show all the endpoints
- Pause on the `/recommendations` endpoint (the main one)
- Maybe expand it to show the request/response schema

**Timing:** 15 seconds

---

### Shot 2: MCP Server Code (30 seconds)
**Open in code editor:** `mcp_server.py`

**What to show:**
- Start at the top (imports and setup)
- Scroll down to the `@server.list_tools()` section
- Pause to show the three tools defined
- Scroll down to `@server.call_tool()` function
- Pause to show the error handling

**Timing:** 30 seconds

---

### Shot 3: Recommendation Engine Code (45 seconds)
**Open in code editor:** `services/recommendation_engine.py`

**What to show:**
- Scroll to find the `_apply_partner_rules` function (around line 80-120)
- Pause to show the category exclusion logic with `.lower()`
- Show the recommendation cap logic
- Show the `rules_applied` list being built
- Show the return statement

**Timing:** 45 seconds

---

### Shot 4: Response Model Code (20 seconds)
**Open in code editor:** `models/recommendation.py`

**What to show:**
- Scroll to the `RecommendationResponse` class
- Pause to show all the fields:
  - member_id
  - partner_id
  - recommendations
  - total_available
  - total_returned
  - rules_applied

**Timing:** 20 seconds

---

### Shot 5: Live Demo (90 seconds)
**Open terminal and run:** `python3 cli_demo.py`

**What to show:**
- Make sure terminal is visible and text is readable
- Run the command
- Let it run completely - don't skip anything
- The demo will show:
  - Scenario 1: Platinum member with cruise exclusion
  - Scenario 2: Gold member with 3-recommendation cap
- Just let it play out naturally

**Timing:** 90 seconds (the demo runs automatically)

---

### Shot 6: README or Code (Optional - 10 seconds)
**Show:** README.md Section C (AI Usage Log) or back to recommendation_engine.py

**What to show:**
- Just a final shot to wrap up
- Could show the AI usage log
- Or show the code one more time

**Timing:** 10 seconds

---

## Total Recording Time: ~3-4 minutes

---

## How to Record

### Option 1: QuickTime (Built-in Mac)
1. Open QuickTime Player
2. File → New Screen Recording
3. Click record
4. Select your screen area (or full screen)
5. Hit record and follow the shot list above
6. Press Stop in menu bar when done
7. Save as: `arrivia-screen-recording.mov`

### Option 2: Screenshot App (Mac)
1. Press: Cmd + Shift + 5
2. Click "Record Selected Portion" or "Record Entire Screen"
3. Hit Record
4. Follow shot list
5. Click Stop in menu bar
6. Saves automatically to Desktop

---

## Tips

- **Don't rush** - take your time showing each section
- **Make text readable** - zoom in if needed (Cmd + Plus in browser/editor)
- **Smooth scrolling** - scroll slowly so viewers can see
- **Pause on important parts** - give viewers time to read
- **Don't worry about perfection** - you can always re-record a section

---

## After Recording

1. **Save the video file**
2. **Import into iMovie, Final Cut, or any video editor**
3. **Add voiceover** using the VIDEO_SCRIPT.md
4. **Export as MP4**
5. **Name it:** `arrivia-walkthrough-matthew-hendrickson.mp4`

---

## Ready to Record?

1. Make sure API is still running (check http://localhost:8000/docs)
2. Open all the files listed above in your code editor
3. Have terminal ready to run cli_demo.py
4. Start screen recording
5. Follow the shot list above
6. Stop recording when done

**You got this! Just capture the visuals - worry about the voiceover later.** 🎥

