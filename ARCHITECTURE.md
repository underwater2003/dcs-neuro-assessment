# Technical Architecture
## Neurological Exam Voice Assistant

### System Overview

```
┌─────────────────────────────────────────────────────────┐
│                   USER INTERFACE                         │
│  (Terminal-based Menu System + PTT Voice Input)         │
└────────────┬────────────────────────────────────────────┘
             │
             ↓
┌─────────────────────────────────────────────────────────┐
│              APPLICATION COORDINATOR                     │
│           (NeuroExamAssistant Class)                    │
└─┬───────┬─────────┬─────────────┬──────────────────────┘
  │       │         │             │
  ↓       ↓         ↓             ↓
┌────┐ ┌──────┐ ┌──────────┐ ┌──────────┐
│Reg │ │Audio │ │ Whisper  │ │   PDF    │
│istry│ │Record│ │Transcribe│ │Generator │
└────┘ └──────┘ └──────────┘ └──────────┘
  │       │         │             │
  ↓       ↓         ↓             ↓
┌────┐ ┌──────┐ ┌──────────┐ ┌──────────┐
│JSON│ │ WAV  │ │  Model   │ │   PDF    │
│File│ │ File │ │  Cache   │ │  Output  │
└────┘ └──────┘ └──────────┘ └──────────┘
```

### Core Components

#### 1. DiverRegistry (Data Layer)
**Purpose:** Manage pre-populated diver information

**Data Structure:**
```python
{
  "diver_id": {
    "name": str,
    "dob": str,  # DD/MM/YYYY
    "company": str,
    "last_exam": datetime | None
  }
}
```

**Methods:**
- `load_registry()` - Read from JSON file
- `save_registry()` - Write to JSON file
- `add_diver()` - Add new diver
- `get_diver()` - Retrieve diver info

**Storage:** `diver_registry.json`

#### 2. AudioRecorder (Input Layer)
**Purpose:** Capture voice input via PTT

**Key Parameters:**
- Sample Rate: 16000 Hz (optimal for Whisper)
- Format: 16-bit PCM
- Channels: Mono
- Chunk Size: 1024 samples

**Methods:**
- `record_audio(output_filename, key='space')` - PTT recording

**Technology:**
- **PyAudio** - Python bindings for PortAudio
- **Wave** - WAV file I/O

**Flow:**
```
User presses SPACE
    ↓
Open audio stream
    ↓
Capture frames while recording
    ↓
User presses SPACE again
    ↓
Close stream
    ↓
Save as WAV file
```

#### 3. WhisperTranscriber (Processing Layer)
**Purpose:** Convert speech to text offline

**Model Selection:**
| Model  | Size   | Speed | Accuracy | Use Case          |
|--------|--------|-------|----------|-------------------|
| tiny   | ~75MB  | Fast  | Lower    | Testing           |
| base   | ~150MB | Good  | Good     | **CURRENT**       |
| small  | ~500MB | OK    | Better   | Production option |
| medium | ~1.5GB | Slow  | Best     | High accuracy     |

**Current Configuration:**
- Model: `base`
- Language: Auto-detect (supports English + others)
- Task: Transcribe

**Methods:**
- `transcribe(audio_file)` - Convert WAV to text

**Technology:**
- **OpenAI Whisper** - State-of-the-art speech recognition
- **PyTorch** - Deep learning framework (dependency)
- **NumPy** - Numerical operations

**Performance:**
- ~1-2 seconds per 10 seconds of audio (base model)
- Runs on CPU (no GPU required)
- Offline operation (no internet after initial model download)

#### 4. NeurologicalExam (Data Model)
**Purpose:** Structured data container for exam results

**Schema:**
```python
{
  "diver_info": {...},
  "exam_info": {...},
  "general": {
    "pain": bool,
    "pain_score": int (0-10),
    "temperature": float,
    "skin_rashes": bool,
    ...
  },
  "nervous_system": {
    "consciousness": str,
    "pupils_equal_reactive": bool,
    "visual_disturbance": bool,
    "nystagmus": bool,
    "vertigo": bool,
    "headache": bool,
    "headache_score": int (0-10),
    "cranial_nerves": {...},
    "voluntary_movement": {
      "r_shoulder": bool,
      "l_shoulder": bool,
      ...
    },
    "reflexes": {...},
    "sensory": {...}
  },
  "coordination": {
    "finger_nose_test": bool,
    "heel_shin_test": bool,
    "romberg_test": str,
    "romberg_seconds": int,
    ...
  }
}
```

**Methods:**
- `update_from_voice(transcription, section)` - Parse voice input

**Mapping to DMAC-01:**
- Direct field-to-field correspondence
- Part 3, Section A: General
- Part 3, Section D: Nervous System
- Coordination tests

#### 5. PDFGenerator (Output Layer)
**Purpose:** Generate DMAC-01 Part 3 compliant PDFs

**Technology:**
- **ReportLab** - PDF generation library
- **Canvas API** - Low-level drawing

**Layout:**
- Page Size: US Letter (8.5" × 11")
- Margins: 1 inch all sides
- Font: Helvetica (standard, bold, italic variants)
- Font Sizes: 16pt (title), 12pt (headers), 10pt (body), 8pt (footer)

**Structure:**
```
┌─────────────────────────────────┐
│ TITLE: DMAC 01 Part 3           │ 16pt Bold
├─────────────────────────────────┤
│ DIVER INFORMATION               │ 12pt Bold
│ - Name, DOB, Age                │ 10pt
│ - Company, Location             │
├─────────────────────────────────┤
│ EXAMINATION DETAILS             │ 12pt Bold
│ - Date, Time, Examiner          │ 10pt
│ - Exam Number, Pre/Post         │
├─────────────────────────────────┤
│ SECTION A: GENERAL              │ 12pt Bold
│ - Pain assessment               │ 10pt
│ - Temperature                   │
│ - Injuries, Rashes              │
├─────────────────────────────────┤
│ SECTION D: NERVOUS SYSTEM       │ 12pt Bold
│ - Consciousness                 │ 10pt
│ - Pupils                        │
│ - Vision/Hearing                │
│ - Cranial Nerves                │ 11pt Bold
│   * Eye movements               │ 10pt
│   * Facial sensation/movement   │
│ - Voluntary Movement            │ 11pt Bold
│   * All extremities (R/L)       │ 9pt
│ - Reflexes                      │
│ - Sensory examination           │
├─────────────────────────────────┤
│ COORDINATION TESTS              │ 11pt Bold
│ - Finger-nose                   │ 10pt
│ - Heel-shin                     │
│ - Romberg                       │
├─────────────────────────────────┤
│ Footer: Timestamp, Reference    │ 8pt Italic
└─────────────────────────────────┘
```

**Methods:**
- `generate_dmac01_part3(exam_data, filename)` - Create PDF

**Output:**
- Location: `/mnt/user-data/outputs/`
- Naming: `NeuroExam_[Name]_[Timestamp].pdf`
- Format: PDF 1.4 compatible

#### 6. NeuroExamAssistant (Controller)
**Purpose:** Main application coordinator

**Responsibilities:**
- User interaction flow
- Component orchestration
- Error handling
- Data validation

**Methods:**
- `start_new_exam()` - Initialize examination
- `voice_assessment_section()` - Record & transcribe section
- `run_neurological_assessment()` - Complete exam workflow
- `generate_report()` - Create final PDF
- `manage_registry()` - Diver database operations

### Data Flow

#### New Examination Flow
```
1. User selects "Start New Examination"
   ↓
2. System prompts for diver info
   ↓
3. Check DiverRegistry
   ├─ Found: Auto-populate fields
   └─ Not found: Manual entry
   ↓
4. Prompt for exam details (location, examiner, etc.)
   ↓
5. Initialize NeurologicalExam object
   ↓
6. Ready for voice assessments
```

#### Voice Assessment Flow
```
1. System displays section prompt
   ↓
2. User presses SPACE (PTT start)
   ↓
3. AudioRecorder captures voice
   ↓
4. User presses SPACE (PTT stop)
   ↓
5. Save temporary WAV file
   ↓
6. WhisperTranscriber processes audio
   ↓
7. Display transcription to user
   ↓
8. Parse text → update NeurologicalExam
   ↓
9. Delete temporary audio file
   ↓
10. Move to next section or return to menu
```

#### PDF Generation Flow
```
1. User selects "Generate PDF Report"
   ↓
2. Validate exam data completeness
   ↓
3. PDFGenerator creates canvas
   ↓
4. Render header (diver info, exam details)
   ↓
5. Render Section A (General)
   ↓
6. Render Section D (Nervous System)
   ├─ Consciousness & mental status
   ├─ Eye/vision examination
   ├─ Cranial nerves
   ├─ Voluntary movement (all extremities)
   ├─ Reflexes
   └─ Sensory examination
   ↓
7. Render Coordination Tests
   ↓
8. Render footer (timestamp, references)
   ↓
9. Save PDF to outputs directory
   ↓
10. Return file path to user
```

### File System Structure

```
project_root/
│
├── neuro_exam_assistant.py      # Main application (500+ lines)
├── diver_registry.json           # Diver database
├── requirements.txt              # Python dependencies
├── install_mac.sh                # Installation script
├── README.md                     # Full documentation
│
├── /tmp/                         # Temporary audio files
│   └── neuro_exam_*.wav          # (auto-deleted after transcription)
│
└── /mnt/user-data/outputs/       # PDF output directory
    └── NeuroExam_*.pdf           # Generated reports
```

### Dependencies

```
openai-whisper==20231117
  ├── torch (PyTorch)
  ├── torchaudio
  ├── numpy
  ├── tiktoken
  └── ffmpeg-python

pyaudio==0.2.14
  └── PortAudio (system library)

numpy==1.26.4

reportlab==4.1.0
  └── Pillow

keyboard==0.13.5
```

### Performance Characteristics

**Initialization:**
- First run: ~10-30 seconds (Whisper model download)
- Subsequent runs: ~2-3 seconds (model loading)

**Audio Recording:**
- Real-time capture
- Minimal latency
- Buffer size: 1024 samples

**Transcription:**
- ~1-2 seconds per 10 seconds of audio (base model)
- CPU utilization: 100% during transcription
- Memory: ~500MB for base model

**PDF Generation:**
- ~1 second for typical report
- Output size: ~50-100KB

**Total Workflow:**
- Complete 12-section exam: ~10-15 minutes
- Including transcription time: ~12-20 minutes

### Security Considerations

**Data Privacy:**
- All processing happens locally
- No data transmitted to external servers
- Audio files deleted after transcription
- Registry stored in plain JSON (consider encryption for production)

**Access Control:**
- File system permissions
- Consider implementing user authentication for production

**Data Integrity:**
- JSON validation on load
- PDF generation error handling
- Backup recommendations in README

### Platform-Specific Notes

**macOS:**
- Requires microphone permissions
- May need Xcode Command Line Tools for some dependencies
- Keyboard module may require accessibility permissions

**Future Raspberry Pi Port:**
- Replace PyAudio with platform-specific audio
- Implement GPIO-based PTT button
- Add touchscreen GUI (tkinter or Kivy)
- Optimize Whisper for ARM architecture
- Consider model quantization for performance

### Extension Points

**Easy Customizations:**
1. **Change Whisper Model:**
   ```python
   # Line ~160
   self.transcriber = WhisperTranscriber(model_name="small")
   ```

2. **Add New Assessment Sections:**
   ```python
   # Add to sections list in run_neurological_assessment()
   sections.append(("Section Name", "Prompt text"))
   ```

3. **Customize PDF Layout:**
   ```python
   # Modify PDFGenerator.generate_dmac01_part3()
   # Adjust fonts, spacing, layout
   ```

4. **Add Diver Registry Fields:**
   ```python
   # Extend DiverRegistry data structure
   # Update PDF generator to include new fields
   ```

**Advanced Extensions:**
1. Natural Language Processing for better voice parsing
2. Photo attachment support
3. Digital signature capture
4. Export to DMAC-01 XML format
5. Integration with vessel medical systems
6. Telemetry data capture (heart rate, SpO2)

### Testing Recommendations

**Unit Tests:**
- DiverRegistry CRUD operations
- Audio recording functionality
- Whisper transcription accuracy
- PDF generation completeness

**Integration Tests:**
- Complete examination workflow
- Registry lookup → voice → PDF pipeline
- Error handling and recovery

**User Acceptance Testing:**
- Actual diving medics
- Chamber environment testing
- Offshore vessel conditions
- Various accent/voice testing

### Deployment Checklist

- [ ] Install all dependencies
- [ ] Test microphone access
- [ ] Verify Whisper model download
- [ ] Populate diver registry
- [ ] Test complete workflow
- [ ] Verify PDF output quality
- [ ] Train users on PTT operation
- [ ] Create backup procedures
- [ ] Document local workflows
- [ ] Plan Raspberry Pi migration

---

**Architecture Version:** 1.0  
**Target Platform:** macOS (Prototype)  
**Next Phase:** Raspberry Pi Port for Chamber Deployment
