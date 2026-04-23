import re
import socket
import smtplib
import dns.resolver
import time
from email.utils import parseaddr
import config

class EmailVerifier:
    def __init__(self):
        pass
        
    def verify_email(self, email):
        result = {
            'email': email,
            'status': config.STATUS_UNKNOWN,
            'confidence': 0,
            'checks_passed': [],
            'checks_failed': [],
            'details': {}
        }
        
        # Check 1: Syntax Validation
        if not self._check_syntax(email):
            result['status'] = config.STATUS_INVALID
            result['confidence'] = 0
            result['checks_failed'].append('invalid_syntax')
            return result
        result['checks_passed'].append('syntax')
        
        # Extract domain
        local_part, domain = email.split('@')
        result['details']['domain'] = domain
        
        # Check 2: Domain exists
        if not self._check_domain_exists(domain):
            result['status'] = config.STATUS_INVALID
            result['confidence'] = 10
            result['checks_failed'].append('domain_not_found')
            return result
        result['checks_passed'].append('domain_exists')
        
        # Check 3: MX Records
        mx_records = self._get_mx_records(domain)
        if not mx_records:
            result['status'] = config.STATUS_INVALID
            result['confidence'] = 20
            result['checks_failed'].append('no_mx_records')
            return result
        result['checks_passed'].append('mx_records')
        result['details']['mx_servers'] = mx_records[:3]
        
        # Check 4: Disposable email
        if self._is_disposable(domain):
            result['status'] = config.STATUS_RISKY
            result['confidence'] = 40
            result['checks_failed'].append('disposable_email')
            return result
        result['checks_passed'].append('not_disposable')
        
        # Check 5: Role-based
        if local_part.lower() in config.ROLE_PATTERNS:
            result['status'] = config.STATUS_RISKY
            result['confidence'] = 50
            result['checks_failed'].append('role_based')
            return result
        
        # Check 6: SMTP Verification
        smtp_result = self._smtp_verify(email, mx_records)
        
        if smtp_result == 'valid':
            result['status'] = config.STATUS_VALID
            result['confidence'] = config.CONFIDENCE_VALID
            result['checks_passed'].append('smtp_valid')
        elif smtp_result == 'invalid':
            result['status'] = config.STATUS_INVALID
            result['confidence'] = config.CONFIDENCE_INVALID
            result['checks_failed'].append('mailbox_not_found')
        else:
            result['status'] = config.STATUS_UNKNOWN
            result['confidence'] = config.CONFIDENCE_UNKNOWN
            result['checks_failed'].append('smtp_timeout')
        
        return result
    
    def _check_syntax(self, email):
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return bool(re.match(pattern, email))
    
    def _check_domain_exists(self, domain):
        try:
            dns.resolver.resolve(domain, 'A')
            return True
        except:
            return False
    
    def _get_mx_records(self, domain):
        try:
            mx = dns.resolver.resolve(domain, 'MX')
            servers = sorted([(r.preference, str(r.exchange).rstrip('.')) for r in mx])
            return [s for _, s in servers]
        except:
            return []
    
    def _smtp_verify(self, email, mx_records):
        for mx in mx_records[:2]:
            try:
                server = smtplib.SMTP(mx, 25, timeout=config.SMTP_TIMEOUT)
                server.ehlo('verifier.local')
                server.mail('test@local.com')
                code, _ = server.rcpt(email)
                server.quit()
                
                if code == 250:
                    return 'valid'
                elif code in [550, 553]:
                    return 'invalid'
            except:
                continue
        return 'unknown'
    
    def _is_disposable(self, domain):
        return domain.lower() in config.DISPOSABLE_DOMAINS
