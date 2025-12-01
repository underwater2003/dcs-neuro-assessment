#!/usr/bin/env python3
"""
Neurological Exam Voice Assistant for DCS Assessment
Mac Prototype - Offline Speech-to-Text using Whisper
Based on DMAC-01 Part 3 and IMCA D036
"""

import sys
import json
import os
from datetime import datetime
from pathlib import Path

# Check for required modules
try:
    import whisper
    import sounddevice as sd
    import soundfile as sf
    import numpy as np
    from reportlab.lib.pagesizes import letter
    from reportlab.pdfgen import canvas
    from reportlab.lib.units import inch
    DEPENDENCIES_OK = True
except ImportError as e:
    print(f"Missing dependency: {e}")
    print("Run: pip install openai-whisper sounddevice soundfile numpy reportlab keyboard --break-system-packages")
    DEPENDENCIES_OK = False


class DiverRegistry:
    """Simple JSON-based diver registry"""

    def __init__(self, registry_file="diver_registry.json"):
        self.registry_file = registry_file
        self.divers = self.load_registry()

    def load_registry(self):
        """Load diver registry from JSON file"""
        if os.path.exists(self.registry_file):
            with open(self.registry_file, 'r') as f:
                return json.load(f)
        return {}

    def save_registry(self):
        """Save diver registry to JSON file"""
        with open(self.registry_file, 'w') as f:
            json.dump(self.divers, f, indent=2)

    def add_diver(self, diver_id, name, dob, company):
        """Add a diver to the registry"""
        self.divers[diver_id] = {
            "name": name,
            "dob": dob,
            "company": company,
            "last_exam": None
        }
        self.save_registry()

    def get_diver(self, diver_id):
        """Get diver information"""
        return self.divers.get(diver_id)


class AudioRecorder:
    """Handle PTT audio recording using sounddevice"""

    def __init__(self, sample_rate=16000):
        self.sample_rate = sample_rate

    def record_audio(self, output_filename, key='space'):
        """
        Record audio with PTT (Push-To-Talk)
        Press SPACE to start/stop recording
        """
        print(f"\n🎙️  Press [{key.upper()}] to START recording...")
        print(f"   Press [{key.upper()}] again to STOP recording")

        # Wait for initial keypress
        import keyboard
        keyboard.wait(key)

        print("🔴 RECORDING... Press [SPACE] to stop")

        # Record audio
        recording = []

        def callback(indata, frames, time, status):
            """Called for each audio block"""
            if status:
                print(f"Status: {status}")
            recording.append(indata.copy())

        # Start recording
        with sd.InputStream(samplerate=self.sample_rate, channels=1,
                           callback=callback, dtype='float32'):
            # Record until key pressed again
            keyboard.wait(key)

        print("⏹️  Recording stopped")

        # Convert list of arrays to single array
        audio_data = np.concatenate(recording, axis=0)

        # Save as WAV file
        sf.write(output_filename, audio_data, self.sample_rate)

        return output_filename


class WhisperTranscriber:
    """Offline speech-to-text using Whisper"""

    def __init__(self, model_name="base"):
        """
        Initialize Whisper model
        Models: tiny, base, small, medium, large
        base is good balance of speed/accuracy for offline use
        """
        print(f"Loading Whisper model '{model_name}'...")
        self.model = whisper.load_model(model_name)
        print("✓ Model loaded")

    def transcribe(self, audio_file):
        """Transcribe audio file to text"""
        print("🎯 Transcribing audio...")
        result = self.model.transcribe(audio_file)
        return result["text"]


class NeurologicalExam:
    """Structure for neurological examination data"""

    def __init__(self):
        self.data = {
            # Header information
            "diver_info": {
                "family_name": "",
                "first_name": "",
                "age": "",
                "dob": "",
                "company": "",
                "location": ""
            },
            "exam_info": {
                "exam_number": "",
                "date": datetime.now().strftime("%d/%m/%Y"),
                "time": datetime.now().strftime("%H:%M"),
                "examiner_name": "",
                "pre_post_therapy": ""  # Pre or Post
            },

            # Section A: Examination/General
            "general": {
                "pain": None,  # Yes/No
                "pain_details": "",
                "pain_score": None,  # 0-10
                "major_injury": None,
                "injury_details": "",
                "temperature": "",
                "skin_rashes": None,
                "rash_details": ""
            },

            # Section D: Nervous System (Primary focus)
            "nervous_system": {
                "visual_disturbance": None,
                "visual_details": "",
                "headache": None,
                "headache_details": "",
                "headache_score": None,  # 0-10
                "consciousness": "",  # Fully alert, Drowsy, Confused, etc.
                "pupils_equal_reactive": None,
                "pupil_details": "",
                "vertigo": None,
                "normal_vision": None,
                "see_sharply": None,
                "double_vision": None,
                "nystagmus": None,
                "hearing_equal": None,
                "cranial_nerves": {
                    "eye_movements_equal": None,
                    "facial_sensation_normal": None,
                    "facial_movements_normal": None,
                    "swallow_easily": None,
                    "soft_palate_symmetric": None,
                    "shrug_shoulders_equal": None,
                    "tongue_movements_normal": None
                },
                "voluntary_movement": {
                    "r_shoulder": None, "l_shoulder": None,
                    "r_elbow": None, "l_elbow": None,
                    "r_wrist": None, "l_wrist": None,
                    "r_fingers": None, "l_fingers": None,
                    "r_hip": None, "l_hip": None,
                    "r_knee": None, "l_knee": None,
                    "r_ankle": None, "l_ankle": None,
                    "r_toes": None, "l_toes": None
                },
                "weakness": None,
                "weakness_details": "",
                "reflexes": {
                    "triceps_r": "", "triceps_l": "",
                    "biceps_r": "", "biceps_l": "",
                    "knee_r": "", "knee_l": "",
                    "ankle_r": "", "ankle_l": ""
                },
                "plantar_response": "",  # Up/Down/Not clear R/L
                "altered_skin_feelings": None,
                "altered_feelings_details": "",
                "normal_soft_touch": None,
                "soft_touch_details": "",
                "normal_pinprick": None,
                "pinprick_details": "",
                "sensory_level_detected": None,
                "distal_vibration_sensation": None,
                "vibration_details": "",
                "proprioceptive_sense": None,
                "proprioceptive_details": ""
            },

            # Coordination tests
            "coordination": {
                "finger_nose_test": None,
                "heel_shin_test": None,
                "tandem_gait_walk": None,
                "romberg_test": "",  # Positive/Negative
                "romberg_seconds": "",
                "sharpened_romberg_test": "",  # Positive/Negative
                "sharpened_romberg_trials": []  # List of seconds for each trial
            }
        }

    def update_from_voice(self, transcription, section):
        """
        Parse voice transcription and update relevant section
        This is a simplified parser - real implementation would use NLP
        """
        text = transcription.lower()

        # Simple keyword matching for demonstration
        # Real implementation would use more sophisticated NLP

        if section == "pain":
            if "no pain" in text or "pain free" in text:
                self.data["general"]["pain"] = "No"
            elif "pain" in text:
                self.data["general"]["pain"] = "Yes"
                self.data["general"]["pain_details"] = transcription

        elif section == "consciousness":
            if "alert" in text or "fully alert" in text:
                self.data["nervous_system"]["consciousness"] = "Fully alert and orientated"
            elif "drowsy" in text or "sleepy" in text:
                self.data["nervous_system"]["consciousness"] = "Drowsy"
            elif "confused" in text:
                self.data["nervous_system"]["consciousness"] = "Confused"

        elif section == "pupils":
            if "equal" in text and "reactive" in text:
                self.data["nervous_system"]["pupils_equal_reactive"] = "Yes"
            elif "unequal" in text or "not reactive" in text:
                self.data["nervous_system"]["pupils_equal_reactive"] = "No"
                self.data["nervous_system"]["pupil_details"] = transcription

        # Add more parsing rules for other sections...

        return self.data


class PDFGenerator:
    """Generate DMAC-01 Part 3 compatible PDF"""

    def __init__(self, output_dir="./reports"):
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)

    def generate_dmac01_part3(self, exam_data, filename=None):
        """Generate PDF report based on DMAC-01 Part 3 format"""

        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"DMAC01_Part3_{timestamp}.pdf"

        output_path = os.path.join(self.output_dir, filename)

        # Create PDF
        c = canvas.Canvas(output_path, pagesize=letter)
        width, height = letter

        # Title
        c.setFont("Helvetica-Bold", 16)
        c.drawString(1*inch, height - 1*inch, "DMAC 01 Part 3 - Neurological Examination")

        # Diver Information
        c.setFont("Helvetica-Bold", 12)
        c.drawString(1*inch, height - 1.5*inch, "Diver Information")
        c.setFont("Helvetica", 10)

        y = height - 1.8*inch
        diver_info = exam_data.get("diver_info", {})
        c.drawString(1*inch, y, f"Name: {diver_info.get('family_name', '')} {diver_info.get('first_name', '')}")
        y -= 0.2*inch
        c.drawString(1*inch, y, f"DOB: {diver_info.get('dob', '')}  Age: {diver_info.get('age', '')}")
        y -= 0.2*inch
        c.drawString(1*inch, y, f"Company: {diver_info.get('company', '')}  Location: {diver_info.get('location', '')}")

        # Exam Information
        y -= 0.4*inch
        c.setFont("Helvetica-Bold", 12)
        c.drawString(1*inch, y, "Examination Details")
        c.setFont("Helvetica", 10)

        y -= 0.3*inch
        exam_info = exam_data.get("exam_info", {})
        c.drawString(1*inch, y, f"Date: {exam_info.get('date', '')}  Time: {exam_info.get('time', '')}")
        y -= 0.2*inch
        c.drawString(1*inch, y, f"Exam Number: {exam_info.get('exam_number', '')}  Examiner: {exam_info.get('examiner_name', '')}")
        y -= 0.2*inch
        c.drawString(1*inch, y, f"Pre/Post Therapy: {exam_info.get('pre_post_therapy', '')}")

        # General Assessment
        y -= 0.4*inch
        c.setFont("Helvetica-Bold", 12)
        c.drawString(1*inch, y, "Section A: General Assessment")
        c.setFont("Helvetica", 10)

        y -= 0.3*inch
        general = exam_data.get("general", {})
        c.drawString(1*inch, y, f"Pain: {general.get('pain', 'N/A')}  Score: {general.get('pain_score', 'N/A')}/10")
        if general.get('pain_details'):
            y -= 0.2*inch
            c.drawString(1.2*inch, y, f"Details: {general.get('pain_details', '')[:80]}")

        # Nervous System Assessment
        y -= 0.4*inch
        c.setFont("Helvetica-Bold", 12)
        c.drawString(1*inch, y, "Section D: Nervous System")
        c.setFont("Helvetica", 10)

        y -= 0.3*inch
        nervous = exam_data.get("nervous_system", {})

        # Consciousness
        c.drawString(1*inch, y, f"Consciousness: {nervous.get('consciousness', 'N/A')}")
        y -= 0.2*inch

        # Vision/Eyes
        c.drawString(1*inch, y, f"Pupils Equal/Reactive: {nervous.get('pupils_equal_reactive', 'N/A')}")
        y -= 0.2*inch
        c.drawString(1*inch, y, f"Visual Disturbance: {nervous.get('visual_disturbance', 'N/A')}")
        y -= 0.2*inch
        c.drawString(1*inch, y, f"Nystagmus: {nervous.get('nystagmus', 'N/A')}")
        y -= 0.2*inch
        c.drawString(1*inch, y, f"Vertigo: {nervous.get('vertigo', 'N/A')}")
        y -= 0.2*inch

        # Headache
        c.drawString(1*inch, y, f"Headache: {nervous.get('headache', 'N/A')}  Score: {nervous.get('headache_score', 'N/A')}/10")

        # Check if we need a new page
        if y < 2*inch:
            c.showPage()
            y = height - 1*inch
            c.setFont("Helvetica", 10)

        # Cranial Nerves
        y -= 0.4*inch
        c.setFont("Helvetica-Bold", 11)
        c.drawString(1*inch, y, "Cranial Nerves")
        c.setFont("Helvetica", 10)

        y -= 0.3*inch
        cranial = nervous.get("cranial_nerves", {})
        c.drawString(1*inch, y, f"Eye Movements Equal: {cranial.get('eye_movements_equal', 'N/A')}")
        y -= 0.2*inch
        c.drawString(1*inch, y, f"Facial Sensation Normal: {cranial.get('facial_sensation_normal', 'N/A')}")
        y -= 0.2*inch
        c.drawString(1*inch, y, f"Facial Movements Normal: {cranial.get('facial_movements_normal', 'N/A')}")

        # Voluntary Movement
        y -= 0.4*inch
        c.setFont("Helvetica-Bold", 11)
        c.drawString(1*inch, y, "Voluntary Movement")
        c.setFont("Helvetica", 9)

        y -= 0.25*inch
        movement = nervous.get("voluntary_movement", {})
        c.drawString(1*inch, y, f"Shoulders: R={movement.get('r_shoulder', 'N/A')} L={movement.get('l_shoulder', 'N/A')}")
        c.drawString(4*inch, y, f"Hips: R={movement.get('r_hip', 'N/A')} L={movement.get('l_hip', 'N/A')}")
        y -= 0.2*inch
        c.drawString(1*inch, y, f"Elbows: R={movement.get('r_elbow', 'N/A')} L={movement.get('l_elbow', 'N/A')}")
        c.drawString(4*inch, y, f"Knees: R={movement.get('r_knee', 'N/A')} L={movement.get('l_knee', 'N/A')}")
        y -= 0.2*inch
        c.drawString(1*inch, y, f"Wrists: R={movement.get('r_wrist', 'N/A')} L={movement.get('l_wrist', 'N/A')}")
        c.drawString(4*inch, y, f"Ankles: R={movement.get('r_ankle', 'N/A')} L={movement.get('l_ankle', 'N/A')}")

        # Coordination Tests
        y -= 0.4*inch
        c.setFont("Helvetica-Bold", 11)
        c.drawString(1*inch, y, "Coordination Tests")
        c.setFont("Helvetica", 10)

        y -= 0.3*inch
        coord = exam_data.get("coordination", {})
        c.drawString(1*inch, y, f"Finger-Nose Test: {coord.get('finger_nose_test', 'N/A')}")
        y -= 0.2*inch
        c.drawString(1*inch, y, f"Heel-Shin Test: {coord.get('heel_shin_test', 'N/A')}")
        y -= 0.2*inch
        c.drawString(1*inch, y, f"Romberg Test: {coord.get('romberg_test', 'N/A')} ({coord.get('romberg_seconds', '')} sec)")

        # Footer
        c.setFont("Helvetica-Oblique", 8)
        c.drawString(1*inch, 0.75*inch, f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        c.drawString(1*inch, 0.6*inch, "Based on DMAC-01 Rev. 2 (July 2025)")

        # Save PDF
        c.save()

        print(f"\n✓ PDF generated: {output_path}")
        return output_path


class NeuroExamAssistant:
    """Main application coordinator"""

    def __init__(self):
        if not DEPENDENCIES_OK:
            print("\nERROR: Missing required dependencies")
            sys.exit(1)

        self.registry = DiverRegistry()
        self.recorder = AudioRecorder()
        self.transcriber = WhisperTranscriber(model_name="base")
        self.pdf_generator = PDFGenerator()
        self.current_exam = None

    def start_new_exam(self):
        """Start a new neurological examination"""
        print("\n" + "="*60)
        print("NEUROLOGICAL EXAMINATION - NEW ASSESSMENT")
        print("="*60)

        self.current_exam = NeurologicalExam()

        # Get diver information
        print("\n--- Diver Information ---")
        diver_id = input("Diver ID (or press Enter to skip registry lookup): ").strip()

        if diver_id and diver_id in self.registry.divers:
            diver = self.registry.get_diver(diver_id)
            print(f"✓ Found: {diver['name']}")
            self.current_exam.data["diver_info"].update({
                "family_name": diver["name"].split()[-1],
                "first_name": diver["name"].split()[0],
                "dob": diver["dob"],
                "company": diver["company"]
            })
        else:
            # Manual entry
            family_name = input("Family Name: ").strip()
            first_name = input("First Name: ").strip()
            dob = input("Date of Birth (DD/MM/YYYY): ").strip()
            age = input("Age: ").strip()
            company = input("Company: ").strip()

            self.current_exam.data["diver_info"].update({
                "family_name": family_name,
                "first_name": first_name,
                "dob": dob,
                "age": age,
                "company": company
            })

        # Exam information
        location = input("Location/Vessel: ").strip()
        examiner = input("Examiner Name: ").strip()
        pre_post = input("Pre or Post Therapy (Pre/Post): ").strip()

        self.current_exam.data["diver_info"]["location"] = location
        self.current_exam.data["exam_info"]["examiner_name"] = examiner
        self.current_exam.data["exam_info"]["pre_post_therapy"] = pre_post

        print("\n✓ Exam initialized")

    def voice_assessment_section(self, section_name, prompt):
        """Conduct a voice-recorded assessment section"""
        print(f"\n--- {section_name} ---")
        print(f"Prompt: {prompt}")

        # Record audio
        audio_file = f"/tmp/neuro_exam_{section_name.replace(' ', '_').lower()}.wav"
        self.recorder.record_audio(audio_file)

        # Transcribe
        transcription = self.transcriber.transcribe(audio_file)
        print(f"\nTranscribed: {transcription}")

        # Update exam data
        self.current_exam.update_from_voice(transcription, section_name.lower())

        # Clean up audio file
        try:
            os.remove(audio_file)
        except:
            pass

        return transcription

    def run_neurological_assessment(self):
        """Run complete neurological assessment with voice input"""

        sections = [
            ("Consciousness", "Describe the diver's level of consciousness"),
            ("Pain", "Is the diver experiencing any pain? If yes, describe location and intensity"),
            ("Pupils", "Are the pupils equal and reactive to light?"),
            ("Vision", "Any visual disturbances, double vision, or blurred vision?"),
            ("Vertigo", "Is the diver experiencing vertigo or dizziness?"),
            ("Headache", "Any headache? If yes, describe location and rate 0-10"),
            ("Hearing", "Is hearing equal and normal in both ears?"),
            ("Facial Movement", "Are facial movements normal and symmetric?"),
            ("Voluntary Movement", "Test and describe voluntary movement of all extremities"),
            ("Finger-Nose Test", "Describe the result of the finger-to-nose coordination test"),
            ("Heel-Shin Test", "Describe the result of the heel-shin slide test"),
            ("Romberg Test", "Describe the result of the Romberg balance test")
        ]

        print("\n" + "="*60)
        print("VOICE ASSESSMENT SECTIONS")
        print("="*60)
        print("\nYou will be prompted for each assessment section.")
        print("Press SPACE to record your observations.")

        for section, prompt in sections:
            proceed = input(f"\nReady for {section}? (Enter to continue, 'skip' to skip): ").strip().lower()
            if proceed == 'skip':
                continue

            self.voice_assessment_section(section, prompt)

    def generate_report(self):
        """Generate final PDF report"""
        if self.current_exam is None:
            print("ERROR: No active examination")
            return None

        print("\n" + "="*60)
        print("GENERATING PDF REPORT")
        print("="*60)

        diver_name = f"{self.current_exam.data['diver_info']['first_name']}_{self.current_exam.data['diver_info']['family_name']}"
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"NeuroExam_{diver_name}_{timestamp}.pdf"

        pdf_path = self.pdf_generator.generate_dmac01_part3(
            self.current_exam.data,
            filename=filename
        )

        return pdf_path

    def run(self):
        """Main application loop"""
        print("\n" + "="*70)
        print("  NEUROLOGICAL EXAMINATION VOICE ASSISTANT")
        print("  DCS Assessment Tool - Offline Speech-to-Text")
        print("  Based on DMAC-01 Part 3 & IMCA D036")
        print("="*70)

        while True:
            print("\n\nMAIN MENU:")
            print("1. Start New Examination")
            print("2. Continue Current Examination")
            print("3. Generate PDF Report")
            print("4. Manage Diver Registry")
            print("5. Exit")

            choice = input("\nSelect option: ").strip()

            if choice == '1':
                self.start_new_exam()
                self.run_neurological_assessment()

            elif choice == '2':
                if self.current_exam:
                    self.run_neurological_assessment()
                else:
                    print("No active examination. Start a new one first.")

            elif choice == '3':
                pdf_path = self.generate_report()
                if pdf_path:
                    print(f"\n✓ Report saved to: {pdf_path}")

            elif choice == '4':
                self.manage_registry()

            elif choice == '5':
                print("\nExiting...")
                break

    def manage_registry(self):
        """Manage diver registry"""
        print("\n--- Diver Registry ---")
        print("1. View All Divers")
        print("2. Add New Diver")
        print("3. Back")

        choice = input("Select: ").strip()

        if choice == '1':
            if not self.registry.divers:
                print("Registry is empty")
            else:
                for diver_id, info in self.registry.divers.items():
                    print(f"\n{diver_id}: {info['name']} (DOB: {info['dob']}, Company: {info['company']})")

        elif choice == '2':
            diver_id = input("Diver ID: ").strip()
            name = input("Full Name: ").strip()
            dob = input("Date of Birth (DD/MM/YYYY): ").strip()
            company = input("Company: ").strip()
            self.registry.add_diver(diver_id, name, dob, company)
            print(f"✓ Added {name} to registry")


def main():
    """Entry point"""
    try:
        app = NeuroExamAssistant()
        app.run()
    except KeyboardInterrupt:
        print("\n\nInterrupted by user")
    except Exception as e:
        print(f"\nERROR: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
