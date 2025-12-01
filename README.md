# Neurological Examination Voice Assistant
## DCS Assessment Tool - Mac Prototype

### Overview
This is an offline voice-to-PDF tool designed for conducting neurological assessments of divers with potential Decompression Sickness (DCS). The system is based on:

- **DMAC-01 Rev. 2** (July 2025) - Part 3: Neurological Assessment
- **IMCA D036** - Neurological Assessment of a Diver

### Key Features

✅ **Offline Speech-to-Text** - Uses OpenAI Whisper for local transcription (no internet required)  
✅ **PTT (Push-to-Talk)** - Press SPACE to record voice observations  
✅ **Pre-populated Diver Registry** - Quick lookup of diver information  
✅ **DMAC-01 Part 3 Format** - Generates standardized PDF reports  
✅ **Structured Assessment** - Guides through systematic neurological exam  

### System Requirements

- **macOS** 10.15 (Catalina) or later
- **Python** 3.8 or higher
- **Microphone** access
- **Disk Space**: ~2GB for Whisper model

### Installation

1. **Clone or download the files to your Mac**

2. **Run the installation script:**
   ```bash
   chmod +x install_mac.sh
   ./install_mac.sh
   ```

3. **Grant microphone permissions** when prompted by macOS

### Quick Start

```bash
python3 neuro_exam_assistant.py
```

### Usage Guide

#### 1. Starting a New Examination

From the main menu, select option `1` to start a new examination.

You'll be prompted for:
- Diver ID (use registry lookup for pre-populated divers)
- Or manually enter: Name, DOB, Age, Company
- Location/Vessel name
- Examiner name
- Pre/Post therapy status

#### 2. Voice Assessment Sections

The system guides you through key neurological assessment areas:

- **Consciousness Level** - Alert, drowsy, confused, etc.
- **Pain Assessment** - Location, intensity (0-10 scale)
- **Pupil Examination** - Equal, reactive to light
- **Vision Tests** - Disturbances, double vision, blurred vision
- **Vertigo/Balance** - Dizziness, sense of rotation
- **Headache** - Location, intensity rating
- **Hearing** - Equal in both ears
- **Facial Movement** - Symmetry, normal function
- **Voluntary Movement** - All extremities (shoulders, elbows, wrists, fingers, hips, knees, ankles, toes)
- **Coordination Tests**:
  - Finger-to-Nose Test
  - Heel-Shin Slide Test
  - Romberg Balance Test
  - Sharpened Romberg Test

#### 3. Recording Voice Observations

For each section:
1. Read the prompt/question
2. Press **SPACE** to start recording
3. Speak your observations clearly
4. Press **SPACE** again to stop recording
5. The system transcribes your voice and updates the exam data

**Tips for Best Results:**
- Speak clearly and at normal pace
- Minimize background noise
- Use standard medical terminology
- Be specific about laterality (left/right)

#### 4. Generating PDF Report

Select option `3` from the main menu to generate the final PDF report.

The PDF includes:
- Diver identification information
- Examination details (date, time, examiner)
- General assessment (pain, temperature, skin)
- Complete neurological assessment results
- Coordination test results
- Timestamp and DMAC-01 reference

Reports are saved to: `/mnt/user-data/outputs/`

### File Structure

```
neuro_exam_assistant.py    # Main application
diver_registry.json         # Pre-populated diver database
requirements.txt            # Python dependencies
install_mac.sh             # Installation script
README.md                  # This file
```

### Diver Registry Management

#### View Existing Divers
```python
# Registry stores:
{
  "D001": {
    "name": "John Smith",
    "dob": "15/03/1985",
    "company": "Detectt Ltd",
    "last_exam": null
  }
}
```

#### Add New Diver
From main menu, select `4 > 2` and enter diver details.

### DMAC-01 Part 3 Sections Covered

**Section A: Examination/General**
- Pain assessment (location, intensity, VAS score 0-10)
- Temperature
- Major injuries
- Skin rashes/abnormalities

**Section D: Nervous System** (Primary Focus)
- Mental status and consciousness level
- Visual disturbances and eye examination
- Pupil reactions (size, equality, light response)
- Nystagmus (eye flickering)
- Vertigo and balance
- Headache assessment
- Hearing (equal, normal in both ears)
- Cranial nerve examination:
  - Eye movements
  - Facial sensation
  - Facial movements
  - Swallowing
  - Soft palate position
  - Shoulder shrug
  - Tongue movements
- Voluntary movement assessment (all extremities)
- Muscle weakness detection
- Reflex testing (triceps, biceps, knee, ankle)
- Plantar response (Babinski sign)
- Sensory examination:
  - Altered skin sensations (numbness, pins/needles)
  - Soft touch response
  - Pinprick response
  - Sensory level detection
  - Vibration sensation
  - Proprioception (joint position sense)

**Coordination Tests**
- Finger-to-nose test
- Heel-shin slide test
- Tandem gait (heel-to-toe walking)
- Romberg test (balance with eyes closed)
- Sharpened Romberg test (tandem stance)

### IMCA D036 Compliance

The assessment follows IMCA D036 guidelines for:
- Systematic neurological examination
- Co-ordination testing
- Cranial nerve assessment
- Skin sensitivity evaluation
- Extremity strength testing
- Reflex examination

### Offline Operation

**Why Offline is Critical:**
- Chamber operations often lack reliable internet
- Offshore vessels may have limited connectivity
- Data privacy and confidentiality
- No dependency on external services
- Immediate availability in emergencies

**Whisper Model:**
- Downloads once (~150MB for 'base' model)
- Runs locally on your Mac
- No data sent to external servers
- Good accuracy for medical terminology

### Future Enhancements (Raspberry Pi Port)

The current Mac prototype will be ported to Raspberry Pi for:
- **Twin-head chamber deployment**
- **Dedicated hardware** - Always available
- **Touchscreen interface** - Chamber-side operation
- **Network-free operation** - Complete offline capability
- **Backup/sync functionality** - When connectivity available

### Troubleshooting

**Microphone Not Working:**
- Check System Preferences > Security & Privacy > Microphone
- Grant permission to Terminal/Python
- Try recording a test file with QuickTime to verify mic works

**Whisper Model Download Fails:**
- Ensure ~2GB free disk space
- Check internet connection (needed for initial download only)
- Model caches in `~/.cache/whisper/`

**PyAudio Installation Issues:**
- May need to install PortAudio first: `brew install portaudio`
- Then reinstall: `pip3 install --break-system-packages pyaudio`

**Keyboard Module Not Detecting Space:**
- May need root permissions: `sudo python3 neuro_exam_assistant.py`
- Or grant accessibility permissions in System Preferences

### Medical Disclaimer

This tool is designed to **assist** with systematic data collection during neurological examinations. It does NOT:
- Replace clinical judgment
- Provide diagnostic capabilities
- Substitute for medical expertise
- Override physician instructions

Always follow guidance from qualified diving medical officers and adhere to established medical protocols.

### References

1. **DMAC-01 Rev. 2** (July 2025)  
   "Aide Mémoire for Recording and Transmission of Medical Data to Shore"  
   Diving Medical Advisory Committee  
   www.dmac-diving.org

2. **IMCA D 036** (April 2016)  
   "Neurological Assessment of a Diver"  
   International Marine Contractors Association  
   www.imca-int.com

3. **US Navy Diving Manual**  
   Chapter 5A - Neurological Assessment  
   www.operationalmedicine.org

### Support & Feedback

For issues, improvements, or questions:
- Review DMAC-01 and IMCA D036 documentation
- Check system requirements and troubleshooting section
- Consult with diving medical professionals

### License

This prototype is provided for educational and professional use in diving operations. Ensure compliance with local data protection regulations when handling personal medical information.

---

**Version:** 1.0 (Mac Prototype)  
**Last Updated:** December 2024  
**Status:** Development/Testing Phase
