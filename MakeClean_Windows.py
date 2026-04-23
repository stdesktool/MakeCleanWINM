#!/usr/bin/env python3
"""
MakeClean for Windows - Email Verification Tool
With file picker dialog for easy file selection
"""

import os
import sys
import time
import re
import socket
import smtplib
import dns.resolver
from datetime import datetime
from pathlib import Path

# Try to import tkinter for file dialog (Windows GUI)
try:
    import tkinter as tk
    from tkinter import filedialog
    HAS_GUI = True
except:
    HAS_GUI = False

# Configuration
DISPOSABLE_DOMAINS = {
    'mailinator.com', 'guerrillamail.com', 'tempmail.com', 
    '10minutemail.com', 'throwawaymail.com', 'yopmail.com'
}

ROLE_PATTERNS = ['info', 'sales', 'support', 'admin', 'contact', 'webmaster', 'help']

class MakeClean:
    def __init__(self):
        self.version = "1.0.0"
        # Set the base directory to where the EXE is located
        if getattr(sys, 'frozen', False):
            self.base_dir = os.path.dirname(sys.executable)
        else:
            self.base_dir = os.path.dirname(os.path.abspath(__file__))
        
    def select_file_gui(self):
        """Open file picker dialog to select email file"""
        if not HAS_GUI:
            return None
        
        root = tk.Tk()
        root.withdraw()  # Hide the main window
        root.attributes('-topmost', True)  # Bring to front
        
        file_path = filedialog.askopenfilename(
            title="Select Email List File",
            filetypes=[
                ("Text files", "*.txt"),
                ("CSV files", "*.csv"),
                ("All files", "*.*")
            ],
            initialdir=os.path.expanduser("~/Desktop")
        )
        
        root.destroy()
        return file_path if file_path else None
    
    def select_output_file_gui(self):
        """Open save dialog for output file"""
        if not HAS_GUI:
            return None
        
        root = tk.Tk()
        root.withdraw()
        root.attributes('-topmost', True)
        
        file_path = filedialog.asksaveasfilename(
            title="Save Results As",
            defaultextension=".txt",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")],
            initialfile="verified_results.txt"
        )
        
        root.destroy()
        return file_path if file_path else None
    
    def print_banner(self):
        """Display application banner"""
        banner = f"""
╔══════════════════════════════════════════════════════════════╗
║                                                              ║
║   ███╗   ███╗ █████╗ ██╗  ██╗███████╗ ██████╗██╗     ███████╗ █████╗ ███╗   ██╗
║   ████╗ ████║██╔══██╗██║ ██╔╝██╔════╝██╔════╝██║     ██╔════╝██╔══██╗████╗  ██║
║   ██╔████╔██║███████║█████╔╝ █████╗  ██║     ██║     █████╗  ███████║██╔██╗ ██║
║   ██║╚██╔╝██║██╔══██║██╔═██╗ ██╔══╝  ██║     ██║     ██╔══╝  ██╔══██║██║╚██╗██║
║   ██║ ╚═╝ ██║██║  ██║██║  ██╗███████╗╚██████╗███████╗███████╗██║  ██║██║ ╚████║
║   ╚═╝     ╚═╝╚═╝  ╚═╝╚═╝  ╚═╝╚══════╝ ╚═════╝╚══════╝╚══════╝╚═╝  ╚═╝╚═╝  ╚═══╝
║                                                              ║
║                    Email Verification Tool                    ║
║                         v{self.version}                         ║
╚══════════════════════════════════════════════════════════════╝
        """
        print(banner)
    
    def print_menu(self):
        """Display main menu"""
        print("\n" + "="*60)
        print("MAIN MENU")
        print("="*60)
        if HAS_GUI:
            print("1. 📁 Select email file (Browse with file picker)")
        else:
            print("1. 📁 Verify emails from TXT file")
        print("2. 🔍 Test single email (type address)")
        print("3. 📖 View instructions")
        print("4. ❌ Exit")
        print("="*60)
    
    def verify_email(self, email):
        """Verify a single email address"""
        result = {
            'email': email,
            'status': 'unknown',
            'confidence': 0,
            'checks_passed': 0
        }
        
        # Syntax check
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        if not re.match(pattern, email):
            result['status'] = 'invalid'
            result['confidence'] = 0
            return result
        
        try:
            local, domain = email.split('@')
        except:
            result['status'] = 'invalid'
            return result
        
        # Domain check
        try:
            dns.resolver.resolve(domain, 'A')
        except:
            result['status'] = 'invalid'
            result['confidence'] = 10
            return result
        
        # MX check
        try:
            mx = dns.resolver.resolve(domain, 'MX')
            mx_servers = sorted([(r.preference, str(r.exchange).rstrip('.')) for r in mx])
            mx_servers = [s for _, s in mx_servers]
        except:
            result['status'] = 'invalid'
            result['confidence'] = 20
            return result
        
        # Disposable check
        if domain.lower() in DISPOSABLE_DOMAINS:
            result['status'] = 'risky'
            result['confidence'] = 40
            return result
        
        # Role-based check
        if local.lower() in ROLE_PATTERNS:
            result['status'] = 'risky'
            result['confidence'] = 50
            return result
        
        # SMTP check
        for mx in mx_servers[:2]:
            try:
                server = smtplib.SMTP(mx, 25, timeout=10)
                server.ehlo('makeclean.local')
                server.mail('verify@makeclean.local')
                code, _ = server.rcpt(email)
                server.quit()
                
                if code == 250:
                    result['status'] = 'valid'
                    result['confidence'] = 95
                    result['checks_passed'] = 6
                    return result
                elif code in [550, 553]:
                    result['status'] = 'invalid'
                    result['confidence'] = 85
                    result['checks_passed'] = 5
                    return result
            except:
                continue
        
        result['status'] = 'unknown'
        result['confidence'] = 40
        return result
    
    def process_file(self, input_file, output_file):
        """Process email file and verify all emails"""
        print(f"\n📂 Loading file: {input_file}")
        
        # Check if file exists
        if not os.path.exists(input_file):
            print(f"❌ Error: File '{input_file}' not found!")
            return False
        
        # Read emails
        emails = []
        try:
            with open(input_file, 'r', encoding='utf-8') as f:
                for line in f:
                    email = line.strip()
                    if email and not email.startswith('#'):
                        emails.append(email)
            
            emails = list(dict.fromkeys(emails))
            print(f"✅ Loaded {len(emails)} unique emails\n")
        except Exception as e:
            print(f"❌ Error reading file: {e}")
            return False
        
        # Process each email
        results = []
        start_time = time.time()
        
        for idx, email in enumerate(emails, 1):
            progress = (idx / len(emails)) * 100
            print(f"[{idx}/{len(emails)}] ({progress:.1f}%) {email}")
            
            result = self.verify_email(email)
            results.append(result)
            
            emoji = {'valid':'✅', 'invalid':'❌', 'risky':'⚠️', 'unknown':'❓'}.get(result['status'], '📧')
            print(f"  {emoji} {result['status'].upper()} ({result['confidence']}%)\n")
        
        # Save results
        self.save_results(results, output_file)
        clean_file = output_file.replace('.txt', '_clean.txt')
        self.save_clean_list(results, clean_file)
        
        elapsed = time.time() - start_time
        self.print_summary(results, elapsed, output_file, clean_file)
        
        return True
    
    def save_results(self, results, output_file):
        """Save detailed results"""
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write("="*60 + "\n")
            f.write(f"MAKECLEAN VERIFICATION REPORT\n")
            f.write(f"Generated: {datetime.now()}\n")
            f.write("="*60 + "\n\n")
            
            valid = sum(1 for r in results if r['status'] == 'valid')
            invalid = sum(1 for r in results if r['status'] == 'invalid')
            risky = sum(1 for r in results if r['status'] == 'risky')
            
            f.write(f"SUMMARY\n")
            f.write(f"  Valid: {valid}\n")
            f.write(f"  Invalid: {invalid}\n")
            f.write(f"  Risky: {risky}\n\n")
            f.write(f"DETAILED RESULTS\n")
            f.write("-"*30 + "\n\n")
            
            for result in results:
                emoji = {'valid':'✅', 'invalid':'❌', 'risky':'⚠️', 'unknown':'❓'}.get(result['status'], '📧')
                f.write(f"{emoji} {result['email']}\n")
                f.write(f"   Status: {result['status'].upper()}\n")
                f.write(f"   Confidence: {result['confidence']}%\n\n")
    
    def save_clean_list(self, results, output_file):
        """Save only valid emails"""
        valid_emails = [r['email'] for r in results if r['status'] == 'valid']
        
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(f"# MakeClean - Clean Email List\n")
            f.write(f"# Generated: {datetime.now()}\n")
            f.write(f"# Total valid emails: {len(valid_emails)}\n")
            f.write("#" + "="*50 + "\n\n")
            for email in valid_emails:
                f.write(f"{email}\n")
    
    def print_summary(self, results, elapsed, output_file, clean_file):
        """Print verification summary"""
        total = len(results)
        valid = sum(1 for r in results if r['status'] == 'valid')
        invalid = sum(1 for r in results if r['status'] == 'invalid')
        risky = sum(1 for r in results if r['status'] == 'risky')
        unknown = sum(1 for r in results if r['status'] == 'unknown')
        
        print("\n" + "="*60)
        print("VERIFICATION COMPLETE")
        print("="*60)
        print(f"Total emails:   {total}")
        print(f"Time taken:     {elapsed:.2f} seconds")
        print("\nRESULTS:")
        print(f"  ✅ Valid:   {valid} ({valid/total*100:.1f}%) - Safe to send")
        print(f"  ❌ Invalid: {invalid} ({invalid/total*100:.1f}%) - Remove")
        print(f"  ⚠️  Risky:   {risky} ({risky/total*100:.1f}%) - Caution")
        print(f"  ❓ Unknown: {unknown} ({unknown/total*100:.1f}%) - Retry")
        
        print(f"\n📁 Output files saved in: {self.base_dir}")
        print(f"  • Full report: {os.path.basename(output_file)}")
        print(f"  • Clean list:  {os.path.basename(clean_file)}")
    
    def show_instructions(self):
        """Show instructions for Windows users"""
        print("\n" + "="*60)
        print("INSTRUCTIONS")
        print("="*60)
        print("""
1. CREATE YOUR EMAIL LIST:
   - Open Notepad
   - Type one email address per line
   - Save as "emails.txt" on your Desktop
   
   Example:
   test@gmail.com
   user@yahoo.com
   admin@github.com

2. SELECT THE FILE:
   - Choose option 1 from the menu
   - Browse to your emails.txt file
   - Click Open

3. RESULTS:
   - Results are saved in the same folder as MakeClean.exe
   - verified_results.txt = Full report
   - verified_results_clean.txt = Only valid emails

4. USE THE CLEAN LIST:
   - Open verified_results_clean.txt
   - Copy-paste into your email campaign
   - Enjoy <2% bounce rate!
""")
        input("\nPress Enter to continue...")
    
    def run(self):
        """Main application loop"""
        self.print_banner()
        
        # Check if running from temp directory (typical for some Windows setups)
        if getattr(sys, 'frozen', False):
            print(f"\n📁 MakeClean is running from: {self.base_dir}")
            print(f"📁 Results will be saved here\n")
        
        while True:
            self.print_menu()
            choice = input("\nSelect option (1-4): ").strip()
            
            if choice == '1':
                print("\n" + "="*60)
                print("BULK EMAIL VERIFICATION")
                print("="*60)
                
                if HAS_GUI:
                    print("\n📂 Opening file picker...")
                    input_file = self.select_file_gui()
                    if not input_file:
                        print("❌ No file selected!")
                        input("\nPress Enter to continue...")
                        continue
                    print(f"✅ Selected: {input_file}")
                    
                    output_file = self.select_output_file_gui()
                    if not output_file:
                        output_file = os.path.join(self.base_dir, "verified_results.txt")
                        print(f"✅ Using default: {output_file}")
                else:
                    print("\n📝 Enter the path to your email file")
                    print("   (e.g., C:\\Users\\Desktop\\emails.txt)")
                    input_file = input("File path: ").strip()
                    output_file = input("Output file (default: verified_results.txt): ").strip()
                    if not output_file:
                        output_file = os.path.join(self.base_dir, "verified_results.txt")
                
                self.process_file(input_file, output_file)
                input("\nPress Enter to continue...")
                
            elif choice == '2':
                print("\n" + "="*60)
                print("SINGLE EMAIL TEST")
                print("="*60)
                email = input("\nEnter email address: ").strip()
                if email:
                    print(f"\n🔍 Verifying: {email}\n")
                    result = self.verify_email(email)
                    emoji = {'valid':'✅', 'invalid':'❌', 'risky':'⚠️', 'unknown':'❓'}.get(result['status'], '📧')
                    print(f"{emoji} Status: {result['status'].upper()}")
                    print(f"📊 Confidence: {result['confidence']}%")
                input("\nPress Enter to continue...")
                
            elif choice == '3':
                self.show_instructions()
                
            elif choice == '4':
                print("\n✅ Thank you for using MakeClean!\n")
                sys.exit(0)
                
            else:
                print("\n❌ Invalid option! Please choose 1-4")
                time.sleep(1)

if __name__ == "__main__":
    app = MakeClean()
    app.run()
