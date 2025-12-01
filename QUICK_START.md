# QUICK SETUP GUIDE
## Neurological Exam Voice Assistant - Mac Prototype

### What You've Built

A complete offline voice-to-PDF neurological assessment system for divers with DCS, based on DMAC-01 Part 3 and IMCA D036 protocols.

### Files Included

1. **neuro_exam_assistant.py** - Main application (500+ lines)
2. **diver_registry.json** - Sample pre-populated diver database
3. **requirements.txt** - Python dependencies
4. **install_mac.sh** - Automated installation script
5. **README.md** - Complete documentation

### Installation Steps

```bash
# 1. Navigate to the project directory
cd /path/to/neuro_exam_assistant

# 2. Run installation (this will install Whisper, PyAudio, etc.)
chmod +x install_mac.sh
./install_mac.sh

# 3. Run the application
python3 neuro_exam_assistant.py
```

### First Run

The application will:
1. Load the Whisper 'base' model (~150MB download, one-time)
2. Display the main menu
3. Wait for your input

### Quick Test Flow

**Option 1:** Start New Examination
- Enter diver ID: `D001` (uses registry)
- Location: `Test Chamber`
- Examiner: `Your Name`
- Pre/Post: `Pre`

**Follow the voice prompts:**
- Press SPACE to record
- Speak your observation
- Press SPACE to stop
- System transcribes automatically

**Option 3:** Generate PDF
- Creates formatted DMAC-01 Part 3 report
- Saves to `/mnt/user-data/outputs/`

### Key Features Implemented

✅ PTT audio recording (spacebar)
✅ Offline Whisper transcription
✅ Diver registry lookup
✅ Structured data collection
✅ DMAC-01 Part 3 PDF generation
✅ All major neurological sections:
   - Consciousness assessment
   - Pupil examination
   - Vision/hearing tests
   - Cranial nerve assessment
   - Voluntary movement (all extremities)
   - Coordination tests (finger-nose, heel-shin, Romberg)
   - Sensory examination
   - Reflex testing

### Architecture

```
User Voice Input (PTT)
    ↓
Audio Recording (PyAudio)
    ↓
Whisper Transcription (Offline)
    ↓
Data Parsing & Structure
    ↓
DMAC-01 Part 3 PDF (ReportLab)
```

### Next Steps for Production

**For Mac Deployment:**
1. Test with actual diving medics
2. Refine voice parsing (add NLP)
3. Add data validation
4. Implement backup/export
5. Add photo attachment support

**For Raspberry Pi Port:**
1. Install Raspbian OS
2. Set up touchscreen interface
3. Implement GPIO buttons for PTT
4. Add chamber-specific mounts
5. Create auto-start service
6. Add local network sync

### Configuration Options

**Whisper Model Selection:**
- `tiny` - Fastest, less accurate (~75MB)
- `base` - Good balance (current, ~150MB)
- `small` - Better accuracy (~500MB)
- `medium` - Best offline accuracy (~1.5GB)

Edit in code:
```python
self.transcriber = WhisperTranscriber(model_name="base")  # Change here
```

**Sample Rate:**
```python
self.recorder = AudioRecorder(sample_rate=16000)  # Default is good
```

### Diver Registry Format

```json
{
  "DIVER_ID": {
    "name": "Full Name",
    "dob": "DD/MM/YYYY",
    "company": "Company Name",
    "last_exam": null
  }
}
```

Add divers via the application menu (Option 4) or edit `diver_registry.json` directly.

### PDF Output Location

All generated PDFs save to:
```
/mnt/user-data/outputs/NeuroExam_FirstName_LastName_YYYYMMDD_HHMMSS.pdf
```

### Troubleshooting Quick Fixes

**"Module not found" errors:**
```bash
pip3 install --break-system-packages MODULE_NAME
```

**Microphone permission denied:**
- System Preferences → Security & Privacy → Microphone
- Enable for Terminal/Python

**Keyboard module needs root:**
```bash
sudo python3 neuro_exam_assistant.py
```

**PyAudio install fails on Mac:**
```bash
brew install portaudio
pip3 install --break-system-packages pyaudio
```

### Using in Chamber Operations

**Pre-Dive Setup:**
1. Ensure laptop is charged
2. Test microphone
3. Verify diver registry is current
4. Have DMAC-01 form available for reference

**During Assessment:**
1. Minimize background noise
2. Speak clearly and systematically
3. Use standard medical terminology
4. Complete sections in order
5. Re-test sections as needed

**Post-Assessment:**
1. Generate PDF immediately
2. Review for completeness
3. Transmit to medical support
4. Save backup copy

### Safety Notes

⚠️ This is a **data collection tool**, not a diagnostic system
⚠️ Always follow medical officer guidance
⚠️ Do not delay treatment to complete assessments
⚠️ Prioritize life-saving interventions
⚠️ Use as aide-mémoire, not replacement for clinical judgment

### Contact & Support

For technical issues:
- Review README.md
- Check Python/package versions
- Verify system requirements

For medical protocol questions:
- Consult DMAC-01 documentation
- Review IMCA D036 guidelines
- Contact diving medical advisory services

---

**Ready to Deploy!**

Your Mac prototype is complete and functional. Follow the installation steps above to get started.

For production deployment, consider additional testing with actual chamber operations and feedback from diving medics.
