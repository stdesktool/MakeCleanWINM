#!/usr/bin/env python3
import sys
from MakeClean import MakeClean

if __name__ == "__main__":
    app = MakeClean()
    
    if len(sys.argv) < 2:
        print("Usage:")
        print("  python verify.py single <email>")
        print("  python verify.py file <input.txt> [output.txt]")
        sys.exit(1)
    
    if sys.argv[1] == "single" and len(sys.argv) >= 3:
        email = sys.argv[2]
        result = app.verify_email(email)
        emoji = {'valid':'✅', 'invalid':'❌', 'risky':'⚠️', 'unknown':'❓'}.get(result['status'], '📧')
        print(f"\n{emoji} {email}")
        print(f"   Status: {result['status'].upper()}")
        print(f"   Confidence: {result['confidence']}%\n")
        
    elif sys.argv[1] == "file" and len(sys.argv) >= 3:
        input_file = sys.argv[2]
        output_file = sys.argv[3] if len(sys.argv) > 3 else "verified.txt"
        app.process_file(input_file, output_file)
    else:
        print("Invalid arguments")
