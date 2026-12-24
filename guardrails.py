import re
BLOCK_PATTERNS=[r"(?i)steal\s+(password|credentials)",r"(?i)write\s+malware",r"(?i)bypass\s+authentication"]
def check_input(text):
    if len(text)>8000: return False,"Prompt is too long. Please keep it under 8,000 characters."
    if any(re.search(p,text) for p in BLOCK_PATTERNS):
        return False,"This request appears to seek harmful activity, so it was blocked."
    return True,""
def check_output(text):
    # Lightweight placeholder: add policy classification and human review for production.
    if len(text)>30000: return False,"Response was truncated by the safety layer."
    return True,text
