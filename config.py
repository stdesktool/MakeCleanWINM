import os

# Disposable email domains
DISPOSABLE_DOMAINS = {
    'mailinator.com', 'guerrillamail.com', 'tempmail.com', 
    '10minutemail.com', 'throwawaymail.com', 'yopmail.com',
}

# Role-based email patterns
ROLE_PATTERNS = ['info', 'sales', 'support', 'admin', 'contact', 
                  'webmaster', 'help', 'office', 'hello']

# SMTP settings
SMTP_TIMEOUT = 10
MAX_RETRIES = 3

# Performance settings
MAX_WORKERS = 5
RATE_LIMIT_PER_DOMAIN = 10

# Status codes
STATUS_VALID = 'valid'
STATUS_INVALID = 'invalid'
STATUS_RISKY = 'risky'
STATUS_UNKNOWN = 'unknown'

# Confidence scores
CONFIDENCE_VALID = 95
CONFIDENCE_INVALID = 85
CONFIDENCE_RISKY = 60
CONFIDENCE_UNKNOWN = 40

# Create directories
os.makedirs('uploads', exist_ok=True)
os.makedirs('results', exist_ok=True)
os.makedirs('logs', exist_ok=True)
