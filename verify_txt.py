#!/usr/bin/env python3
"""
Email Verifier for TXT Files
Input: .txt file with one email per line
Output: .txt file with verification results
"""

import sys
import time
from datetime import datetime
from verifier_txt import EmailVerifier
import config

class TXTEmailVerifier:
    def __init__(self):
        self.verifier = EmailVerifier()
        self.results = []
        
    def process_txt(self, input_file, output_file):
        """Process TXT file and verify all emails"""
        
        # Display header
        print(f"\n{'='*60}")
        print(f"📧 TXT EMAIL VERIFIER")
        print(f"{'='*60}")
        print(f"Input file:  {input_file}")
        print(f"Output file: {output_file}")
        print(f"{'='*60}\n")
        
        # Read emails from TXT file
        emails = []
        try:
            with open(input_file, 'r') as f:
                for line in f:
                    email = line.strip()
                    if email and not email.startswith('#'):  # Skip empty lines and comments
                        emails.append(email)
            
            # Remove duplicates while preserving order
            seen = set()
            unique_emails = []
            for email in emails:
                if email not in seen:
                    seen.add(email)
                    unique_emails.append(email)
            
            emails = unique_emails
            print(f"✅ Loaded {len(emails)} unique email addresses\n")
            
        except FileNotFoundError:
            print(f"❌ Error: File '{input_file}' not found!")
            return
        except Exception as e:
            print(f"❌ Error reading file: {e}")
            return
        
        # Verify each email
        start_time = time.time()
        valid_count = 0
        invalid_count = 0
        risky_count = 0
        unknown_count = 0
        
        for idx, email in enumerate(emails, 1):
            # Progress indicator
            progress = (idx / len(emails)) * 100
            print(f"[{idx}/{len(emails)}] ({progress:.1f}%) Verifying: {email}")
            
            # Verify the email
            result = self.verifier.verify_email(email)
            self.results.append(result)
            
            # Count statuses
            if result['status'] == config.STATUS_VALID:
                valid_count += 1
                print(f"  ✅ VALID (Confidence: {result['confidence']}%)\n")
            elif result['status'] == config.STATUS_INVALID:
                invalid_count += 1
                print(f"  ❌ INVALID (Confidence: {result['confidence']}%)\n")
            elif result['status'] == config.STATUS_RISKY:
                risky_count += 1
                print(f"  ⚠️  RISKY (Confidence: {result['confidence']}%)\n")
            else:
                unknown_count += 1
                print(f"  ❓ UNKNOWN (Confidence: {result['confidence']}%)\n")
            
            # Progress update every 10 emails
            if idx % 10 == 0:
                elapsed = time.time() - start_time
                rate = idx / elapsed if elapsed > 0 else 0
                remaining = (len(emails) - idx) / rate if rate > 0 else 0
                print(f"📊 Progress: {idx}/{len(emails)} - Rate: {rate:.1f} emails/sec")
                print(f"⏱️  Estimated remaining: {remaining/60:.1f} minutes\n")
        
        # Save results to TXT file
        self.save_results_to_txt(output_file, valid_count, invalid_count, risky_count, unknown_count)
        
        # Print summary
        elapsed = time.time() - start_time
        self.print_summary(valid_count, invalid_count, risky_count, unknown_count, len(emails), elapsed)
        
        # Also save a clean list of valid emails
        self.save_clean_list(output_file.replace('.txt', '_clean.txt'))
        
        print(f"\n📁 Results saved to:")
        print(f"   • Full results: {output_file}")
        print(f"   • Clean emails: {output_file.replace('.txt', '_clean.txt')}")
    
    def save_results_to_txt(self, output_file, valid_count, invalid_count, risky_count, unknown_count, total_emails):
        """Save verification results to TXT file"""
        with open(output_file, 'w') as f:
            # Write header
            f.write("="*60 + "\n")
            f.write("EMAIL VERIFICATION REPORT\n")
            f.write("="*60 + "\n")
            f.write(f"Generated: {datetime.now()}\n")
            f.write(f"Total emails processed: {total_emails}\n\n")
            
            # Write summary
            f.write("SUMMARY\n")
            f.write("-"*30 + "\n")
            f.write(f"✅ Valid:   {valid_count} ({valid_count/total_emails*100:.1f}%)\n")
            f.write(f"❌ Invalid: {invalid_count} ({invalid_count/total_emails*100:.1f}%)\n")
            f.write(f"⚠️  Risky:   {risky_count} ({risky_count/total_emails*100:.1f}%)\n")
            f.write(f"❓ Unknown: {unknown_count} ({unknown_count/total_emails*100:.1f}%)\n\n")
            
            # Write detailed results
            f.write("DETAILED RESULTS\n")
            f.write("-"*30 + "\n\n")
            
            for result in self.results:
                emoji = {'valid':'✅', 'invalid':'❌', 'risky':'⚠️', 'unknown':'❓'}.get(result['status'], '📧')
                f.write(f"{emoji} {result['email']}\n")
                f.write(f"   Status: {result['status'].upper()}\n")
                f.write(f"   Confidence: {result['confidence']}%\n")
                f.write(f"   Checks passed: {len(result['checks_passed'])}/6\n")
                if result['details'].get('domain'):
                    f.write(f"   Domain: {result['details']['domain']}\n")
                f.write("\n")
    
    def save_clean_list(self, output_file):
        """Save only valid emails to a clean list"""
        with open(output_file, 'w') as f:
            f.write(f"# Clean email list - Generated {datetime.now()}\n")
            f.write(f"# Total valid emails: {sum(1 for r in self.results if r['status'] == config.STATUS_VALID)}\n")
            f.write("#" + "="*50 + "\n\n")
            
            for result in self.results:
                if result['status'] == config.STATUS_VALID:
                    f.write(f"{result['email']}\n")
    
    def print_summary(self, valid_count, invalid_count, risky_count, unknown_count, total, elapsed):
        """Print summary to console"""
        print(f"\n{'='*60}")
        print(f"✅ VERIFICATION COMPLETE")
        print(f"{'='*60}")
        print(f"Total emails:   {total}")
        print(f"Time taken:     {elapsed:.2f} seconds ({elapsed/60:.2f} minutes)")
        print(f"Rate:           {total/elapsed:.2f} emails/sec")
        print(f"\n{'='*60}")
        print(f"RESULTS SUMMARY")
        print(f"{'='*60}")
        print(f"✅ Valid:   {valid_count} ({valid_count/total*100:.1f}%) - Safe to send")
        print(f"❌ Invalid: {invalid_count} ({invalid_count/total*100:.1f}%) - Remove from list")
        print(f"⚠️  Risky:   {risky_count} ({risky_count/total*100:.1f}%) - Send with caution")
        print(f"❓ Unknown: {unknown_count} ({unknown_count/total*100:.1f}%) - Retry later")
        
        # Recommendations
        print(f"\n💡 RECOMMENDATIONS:")
        print(f"-"*30)
        if invalid_count > 0:
            print(f"  • Remove {invalid_count} invalid email addresses to prevent bounces")
        if risky_count > 0:
            print(f"  • Review {risky_count} risky addresses before sending")
        if valid_count > 0:
            print(f"  • Safe to send to {valid_count} validated addresses")
        
        # Bounce prevention estimate
        bounce_prevented = invalid_count
        bounce_percentage = (invalid_count / total) * 100 if total > 0 else 0
        print(f"\n🎯 BOUNCE PREVENTION:")
        print(f"  • Without verification: ~{bounce_percentage:.1f}% bounce rate")
        print(f"  • After verification:   <2% bounce rate")
        print(f"  • Bounces prevented:    {bounce_prevented} emails")

def main():
    print("\n" + "="*60)
    print("📧 TXT EMAIL VERIFIER")
    print("="*60)
    print("\nThis tool verifies email addresses from a TXT file.")
    print("Input format: One email address per line\n")
    
    if len(sys.argv) < 2:
        print("Usage: python verify_txt.py <input.txt> [output.txt]")
        print("\nExamples:")
        print("  python verify_txt.py emails.txt")
        print("  python verify_txt.py emails.txt verified_emails.txt")
        print("\nInput file format (emails.txt):")
        print("  test@gmail.com")
        print("  user@yahoo.com")
        print("  admin@github.com")
        print("  # This is a comment (ignored)")
        print("\nOutput files:")
        print("  - verified_emails.txt : Full verification report")
        print("  - verified_emails_clean.txt : Only valid emails")
        sys.exit(1)
    
    input_file = sys.argv[1]
    output_file = sys.argv[2] if len(sys.argv) > 2 else input_file.replace('.txt', '_verified.txt')
    
    # Ensure .txt extension
    if not output_file.endswith('.txt'):
        output_file += '.txt'
    
    verifier = TXTEmailVerifier()
    verifier.process_txt(input_file, output_file)

if __name__ == "__main__":
    main()
