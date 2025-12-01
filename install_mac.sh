#!/bin/bash
# Installation script for Neurological Exam Voice Assistant
# Mac Prototype Setup

echo "=================================="
echo "Neuro Exam Voice Assistant Setup"
echo "=================================="
echo ""

# Check Python version
python3 --version
if [ $? -ne 0 ]; then
    echo "ERROR: Python 3 not found. Please install Python 3.8+"
    exit 1
fi

echo ""
echo "Installing required Python packages..."
echo ""

# Install dependencies
pip3 install --break-system-packages openai-whisper
pip3 install --break-system-packages pyaudio
pip3 install --break-system-packages numpy
pip3 install --break-system-packages reportlab
pip3 install --break-system-packages keyboard

echo ""
echo "=================================="
echo "Installation Complete!"
echo "=================================="
echo ""
echo "To run the application:"
echo "  python3 neuro_exam_assistant.py"
echo ""
echo "Note: You may need to grant microphone permissions"
echo "when you first run the application."
echo ""
