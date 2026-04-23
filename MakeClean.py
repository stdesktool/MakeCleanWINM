#!/usr/bin/env python3
"""
MakeClean - Professional Email Verification Tool
Terminal interface for Windows/Linux/Mac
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

# Configuration
DISPOSABLE_DOMAINS = {
    'mailinator.com', 'guerrillamail.com', 'tempmail.com', 
    '10minutemail.com', 'throwawaymail.com', 'yopmail.com'
}

ROLE_PATTERNS = ['info', 'sales', 'support', 'admin', 'contact', 'webmaster', 'help']

class MakeClean:
    """Main application class"""
    
    def __init__(self):
        self.version = "1.0.0"
        self.author = "Your Name"
        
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
        print("1. 📁 Verify emails from TXT file")
        print("2. 🔍 Test single email")
        print("3. 📊 View previous results")
        print("4. ⚙️  Settings")
        print("5. ❌ Exit")
        print("="*60)
        
    def verify_email(self, email):
        """Verify a single email address"""
        result = {
            'email': email,
            'status': 'unknown',
            'confidence': 0,
            'checks_passed': 0,
            'details': {}
        }
        
        # Syntax check
        if not self.check_syntax(email):
            result['status'] = 'invalid'
            result['confidence'] = 0
            return result
        
        try:
            local, domain = email.split('@')
        except:
            result['status'] = 'invalid'
            return result
        
        # Domain check
        if not self.check_domain(domain):
            result['status'] = 'invalid'
            result['confidence'] = 10
            return result
        
        # MX check
        mx_servers = self.get_mx_records(domain)
        if not mx_servers:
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
        smtp_result = self.smtp_verify(email, mx_servers)
        
        if smtp_result == 'valid':
            result['status'] = 'valid'
            result['confidence'] = 95
            result['checks_passed'] = 6
        elif smtp_result == 'invalid':
            result['status'] = 'invalid'
            result['confidence'] = 85
            result['checks_passed'] = 5
        else:
            result['status'] = 'unknown'
            result['confidence'] = 40
            result['checks_passed'] = 4
            
        return result
    
    def check_syntax(self, email):
        """Validate email syntax"""
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return bool(re.match(pattern, email))
    
    def check_domain(self, domain):
        """Check if domain exists"""
        try:
            dns.resolver.resolve(domain, 'A')
            return True
        except:
            return False
    
    def get_mx_records(self, domain):
        """Get MX records for domain"""
        try:
            mx = dns.resolver.resolve(domain, 'MX')
            servers = sorted([(r.preference, str(r.exchange).rstrip('.')) for r in mx])
            return [s for _, s in servers]
        except:
            return []
    
    def smtp_verify(self, email, mx_servers):
        """Verify mailbox via SMTP"""
        for mx in mx_servers[:2]:
            try:
                server = smtplib.SMTP(mx, 25, timeout=10)
                server.ehlo('makeclean.local')
                server.mail('verify@makeclean.local')
                code, _ = server.rcpt(email)
                server.quit()
                
                if code == 250:
                    return 'valid'
                elif code in [550, 553]:
                    return 'invalid'
            except:
                continue
        return 'unknown'
    
    def process_file(self, input_file, output_file):
        """Process bulk email file"""
        print(f"\n📂 Loading file: {input_file}")
        
        # Check if file exists
        if not os.path.exists(input_file):
            print(f"❌ Error: File '{input_file}' not found!")
            return False
        
        # Read emails
        emails = []
        try:
            with open(input_file, 'r') as f:
                for line in f:
                    email = line.strip()
                    if email and not email.startswith('#'):
                        emails.append(email)
            
            # Remove duplicates
            emails = list(dict.fromkeys(emails))
            print(f"✅ Loaded {len(emails)} unique emails\n")
            
        except Exception as e:
            print(f"❌ Error reading file: {e}")
            return False
        
        # Process each email
        results = []
        start_time = time.time()
        
        for idx, email in enumerate(emails, 1):
            # Show progress
            progress = (idx / len(emails)) * 100
            print(f"[{idx}/{len(emails)}] ({progress:.1f}%) {email}")
            
            # Verify
            result = self.verify_email(email)
            results.append(result)
            
            # Show result
            emoji = {'valid':'✅', 'invalid':'❌', 'risky':'⚠️', 'unknown':'❓'}.get(result['status'], '📧')
            print(f"  {emoji} {result['status'].upper()} ({result['confidence']}%)\n")
        
        # Save results
        self.save_results(results, output_file)
        clean_file = output_file.replace('.txt', '_clean.txt')
        self.save_clean_list(results, clean_file)
        
        # Show summary
        elapsed = time.time() - start_time
        self.print_summary(results, elapsed, output_file, clean_file)
        
        return True
    
    def save_results(self, results, output_file):
        """Save detailed results"""
        with open(output_file, 'w') as f:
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
        
        with open(output_file, 'w') as f:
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
        if elapsed > 0:
            print(f"Speed:          {total/elapsed:.2f} emails/sec")
        print("\nRESULTS:")
        print(f"  ✅ Valid:   {valid} ({valid/total*100:.1f}%) - Safe to send")
        print(f"  ❌ Invalid: {invalid} ({invalid/total*100:.1f}%) - Remove")
        print(f"  ⚠️  Risky:   {risky} ({risky/total*100:.1f}%) - Caution")
        print(f"  ❓ Unknown: {unknown} ({unknown/total*100:.1f}%) - Retry")
        print("\n💡 RECOMMENDATION:")
        if invalid > 0:
            print(f"  Remove {invalid} invalid emails to prevent hard bounces")
        print(f"\n📁 Output files:")
        print(f"  • Full report: {output_file}")
        print(f"  • Clean list:  {clean_file}")
    
    def test_single_email(self):
        """Test a single email address"""
        print("\n" + "="*60)
        print("SINGLE EMAIL TEST")
        print("="*60)
        email = input("\nEnter email address to verify: ").strip()
        
        if not email:
            print("❌ No email entered!")
            return
        
        print(f"\n🔍 Verifying: {email}\n")
        result = self.verify_email(email)
        
        emoji = {'valid':'✅', 'invalid':'❌', 'risky':'⚠️', 'unknown':'❓'}.get(result['status'], '📧')
        print(f"{emoji} Status: {result['status'].upper()}")
        print(f"📊 Confidence: {result['confidence']}%")
        print(f"✓ Checks passed: {result['checks_passed']}/6")
        
        input("\nPress Enter to continue...")
    
    def view_results(self):
        """View previous verification results"""
        print("\n" + "="*60)
        print("PREVIOUS RESULTS")
        print("="*60)
        
        result_files = list(Path('.').glob('*_verified.txt')) + list(Path('.').glob('*_clean.txt'))
        
        if not result_files:
            print("\n📁 No result files found. Run a verification first!")
            input("\nPress Enter to continue...")
            return
        
        print("\nAvailable files:")
        for idx, file in enumerate(result_files, 1):
            size = file.stat().st_size
            modified = datetime.fromtimestamp(file.stat().st_mtime).strftime("%Y-%m-%d %H:%M:%S")
            print(f"  {idx}. {file.name} ({size} bytes, {modified})")
        
        choice = input("\nEnter file number to view (or 0 to cancel): ").strip()
        if choice.isdigit() and 1 <= int(choice) <= len(result_files):
            file = result_files[int(choice)-1]
            print(f"\n{'='*60}")
            print(f"FILE: {file.name}")
            print('='*60 + "\n")
            
            with open(file, 'r') as f:
                content = f.read()
                # Show first 2000 characters or entire file if smaller
                if len(content) <= 3000:
                    print(content)
                else:
                    print(content[:2000])
                    print(f"\n... (file truncated, total {len(content)} characters)")
                    print(f"View full file: cat {file.name}")
        else:
            print("\n❌ Cancelled.")
        
        input("\nPress Enter to continue...")
    
    def settings(self):
        """Display settings menu"""
        print("\n" + "="*60)
        print("SETTINGS")
        print("="*60)
        print("\nCurrent Configuration:")
        print(f"  • SMTP Port: 25")
        print(f"  • Connection Timeout: 10 seconds")
        print(f"  • Max Workers: 1 (sequential)")
        print(f"  • Disposable Domains: {len(DISPOSABLE_DOMAINS)}")
        print(f"  • Role Patterns: {len(ROLE_PATTERNS)}")
        print("\nTo modify settings, edit the source code.")
        print("For advanced configuration, use the web interface version.")
        input("\nPress Enter to continue...")
    
    def run(self):
        """Main application loop"""
        self.print_banner()
        
        while True:
            self.print_menu()
            choice = input("\nSelect option (1-5): ").strip()
            
            if choice == '1':
                print("\n" + "="*60)
                print("BULK EMAIL VERIFICATION")
                print("="*60)
                print("\n📝 Instructions:")
                print("  • Create a .txt file with one email per line")
                print("  • Lines starting with '#' are ignored")
                print("  • Example format:")
                print("    test@gmail.com")
                print("    user@yahoo.com")
                print("    # This is a comment")
                print()
                input_file = input("Input file name (e.g., emails.txt): ").strip()
                if not input_file:
                    print("❌ No file specified!")
                    input("\nPress Enter to continue...")
                    continue
                    
                output_file = input("Output file name (default: verified.txt): ").strip()
                if not output_file:
                    output_file = "verified.txt"
                
                self.process_file(input_file, output_file)
                input("\nPress Enter to continue...")
                
            elif choice == '2':
                self.test_single_email()
                
            elif choice == '3':
                self.view_results()
                
            elif choice == '4':
                self.settings()
                
            elif choice == '5':
                print("\n✅ Thank you for using MakeClean!\n")
                sys.exit(0)
                
            else:
                print("\n❌ Invalid option! Please choose 1-5")
                time.sleep(1)

if __name__ == "__main__":
    app = MakeClean()
    app.run()
