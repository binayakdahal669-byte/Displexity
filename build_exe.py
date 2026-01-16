"""
Build script to create executable using PyInstaller
Run: python build_exe.py
"""
import PyInstaller.__main__
import os

# Get the directory of this script
script_dir = os.path.dirname(os.path.abspath(__file__))
chat_agent_path = os.path.join(script_dir, 'chat_agent.py')

PyInstaller.__main__.run([
    chat_agent_path,
    '--onefile',
    '--name=apt',
    '--clean',
    '--noconfirm',
    # Add console flag to keep terminal window
    '--console',
])

print("\n✓ Build complete! Executable 'apt.exe' is in the 'dist' folder.")
