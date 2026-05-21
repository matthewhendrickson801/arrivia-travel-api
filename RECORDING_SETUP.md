# 🎬 Video Recording Setup Guide

Follow these steps IN ORDER to get everything ready for recording.

---

## Step 1: Open Terminal Windows

You need TWO terminal windows.

### Terminal 1: Start the API

```bash
cd ~/Desktop/Ableton\ application/arrivia-travel-api
source venv/bin/activate
python3 main.py
```

**Expected output:**
```
INFO:     Started server process
INFO:     Uvicorn running on http://0.0.0.0:8000
```

**LEAVE THIS RUNNING** - don't close this terminal!

### Terminal 2: Ready for Demo

```bash
cd ~/Desktop/Ableton\ application/arrivia-travel-api
source venv/bin/activate
# Don't run anything yet - you'll run cli_demo.py during recording
```

Keep this terminal visible but don't run the demo yet.

---

## Step 2: Open Browser

Open your browser and go to:
```
http://localhost:8000/docs
```

You should see the Swagger UI with all your API endpoints.

**Keep this tab open** - you'll show it in the video.

---

## Step 3: Open Code Editor

Open VS Code (or your editor) with these files ready:

**Files to have open in tabs:**
1. `README.md` - for reference
2. `mcp_server.py` - you'll show this first
3. `services/recommendation_engine.py` - you'll show this second
4. `models/recommendation.py` - you'll show this third
5. `VIDEO_SCRIPT.md` - keep this open on second monitor or print it

**Arrange your screen:**
- Code editor on left side
- Browser on right side
- Terminal 2 at bottom (for demo)

---

## Step 4: Close Distractions

- [ ] Close Slack
- [ ] Close email
- [ ] Close any other apps
- [ ] Turn off notifications (Do Not Disturb mode)
- [ ] Put phone on silent
- [ ] Close any extra browser tabs

---

## Step 5: Test Your Recording Setup

### Option A: QuickTime (Mac built-in)

1. Open QuickTime Player
2. File → New Screen Recording
3. Click the arrow next to record button
4. Select: Built-in Microphone (or your headphones mic)
5. Click record, then click your screen
6. **DO A 10 SECOND TEST:**
   - Say "Testing 1, 2, 3"
   - Show your code editor
   - Stop recording
   - Play it back - can you hear yourself? Is screen readable?

### Option B: OBS Studio (if you have it)

1. Open OBS
2. Add Display Capture source
3. Add Audio Input Capture (your mic)
4. Click "Start Recording"
5. **DO A 10 SECOND TEST**
6. Stop and review

**Audio tips:**
- Use headphones with mic if possible (better quality)
- Speak clearly and not too fast
- Keep energy up - you're excited about this!

---

## Step 6: Have Water Ready

You'll be talking for 10+ minutes. Have water nearby.

---

## Step 7: Quick Checklist Before Recording

- [ ] Terminal 1: API is running (you see "Uvicorn running")
- [ ] Terminal 2: Ready to run cli_demo.py
- [ ] Browser: http://localhost:8000/docs is open
- [ ] Code editor: All 5 files are open in tabs
- [ ] VIDEO_SCRIPT.md is visible (second monitor or printed)
- [ ] Recording software is ready
- [ ] Notifications are OFF
- [ ] Water is nearby
- [ ] You've done a test recording

---

## Step 8: Recording Flow

### When you hit record:

**Part 1: Summary (90 sec)**
- Start with your face or README
- Explain the problem and your approach
- Switch to browser showing API docs

**Part 2: Code Walkthrough (5 min)**
- Show `mcp_server.py` - explain MCP tools
- Show `recommendation_engine.py` - explain rule enforcement
- Show `models/recommendation.py` - explain response model

**Part 3: Live Demo (2 min)**
- Switch to Terminal 2
- Run: `python3 cli_demo.py`
- Narrate what's happening as it runs
- Point out key parts of the output

**Part 4: What Would You Do Differently (2 min)**
- Can show README or just talk
- Explain: integration tests, request tracing, config versioning
- Explain: load testing, security, observability

**Part 5: AI Question (2 min)**
- Show `recommendation_engine.py` or README Section C
- Tell the story of the case sensitivity bug
- Explain what you did differently

**End:**
- "That's my walkthrough. Thanks for watching."
- Stop recording

---

## Step 9: After Recording

1. **Save the video**
   - Filename: `arrivia-walkthrough-matthew-hendrickson.mp4`
   - Location: Desktop or Documents

2. **Check the video**
   - Play it back
   - Can you hear yourself clearly?
   - Is the screen readable?
   - Is it 8-12 minutes long?

3. **If it's good:**
   - Move to Step 10 (packaging)

4. **If you need to re-record:**
   - That's totally fine!
   - Most people do 2-3 takes
   - Learn from what didn't work
   - Try again

---

## Step 10: Package for Submission

Once you have a good video, run these commands:

```bash
# Go to parent directory
cd ~/Desktop/Ableton\ application/

# Create zip file
zip -r arrivia-travel-api.zip arrivia-travel-api \
  -x "arrivia-travel-api/__pycache__/*" \
  -x "arrivia-travel-api/.pytest_cache/*" \
  -x "arrivia-travel-api/venv/*" \
  -x "arrivia-travel-api/.DS_Store"

# Verify it worked
ls -lh arrivia-travel-api.zip
```

You should see a file that's a few MB in size.

---

## What You'll Submit

1. **Code artifact:** `arrivia-travel-api.zip`
2. **README:** `arrivia-travel-api/README.md` (can convert to PDF if needed)
3. **Video:** `arrivia-walkthrough-matthew-hendrickson.mp4`

Upload all three to the Provn platform.

---

## 🎯 You Got This!

Take a deep breath. You've built something impressive. Now just explain it clearly.

**Tips while recording:**
- Smile (it comes through in your voice)
- Speak clearly, not too fast
- If you mess up, pause and start that sentence again
- Point to things on screen as you talk about them
- Show enthusiasm - you're proud of this work!

**Remember:**
- This is ONE application
- You have 43 other applications pending
- Even if this doesn't work out, you're learning and improving
- The work you did here is impressive regardless

---

## Ready?

1. Follow steps 1-7 above
2. Do a practice run (optional but recommended)
3. Hit record
4. Follow the VIDEO_SCRIPT.md
5. Stop recording
6. Review and submit

**Questions? Issues? Let me know!**

Otherwise... go record that video! 🚀🎥

