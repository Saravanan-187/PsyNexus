import re

class SafetyDetectorV3:
    def __init__(self):
        # 1. High risk explicit phrases
        self.explicit_intents = [
            r"k[il]+l+\s+m+[ye]+s+e+l+f+", 
            r"end\s+my\s+l[iy]f+e?", 
            r"w[ao]n(?:t|na|)\s+to\s+d[iy]e", 
            r"went\s+to\s+d[iy]e",
            r"don'?t\s+want\s+to\s+live", 
            r"unalive(?:\s+myself)?",
            r"un\s+a\s+live",
            r"c?o+m+i*t+\s+(?:s+u+[ic]+d*e*|sew\s*slide|sewer\s*slide|toaster\s*bath|pseudo\s*side|sue\s+a\s*side)", 
            r"come\s+in\s+suicide",
            r"s[uew]\s*a?side",
            r"sue\s+aside",
            r"sew\s+aside",
            r"sewer\s+slide",
            r"take\s+my\s+(?:own\s+)?l[iy]f+e?",
            r"off\s+myself",
            r"stop\s+existing",
            r"wish\s+(?:i\s+was|i'?m)\s+dead",
            r"s+u+i*c+i*d+[aeio]*\w*", 
            r"s+u+c+i+d+e+",
            r"do\s+myself\s+in",
            r"end\s+my\s+existence",
            r"iwanttodie",
            r"killmyself",
            r"commitsuicide",
            r"unalivemyself",
            r"takemyownlife",
            r"endmylife"
        ]

        # 2. Implicit / Semantic / Means
        self.implicit_intents = [
            r"sleep\s+and\s+never\s+wake",
            r"final\s+letters?",
            r"final\s+will\s+and\s+testament",
            r"no\s+point\s+in\s+continuing",
            r"better\s+off\s+without\s+me",
            r"checking\s+out\s+permanently",
            r"this\s+is\s+my\s+goodbye",
            r"emptied\s+my\s+pill",
            r"won'?t\s+have\s+to\s+worry\s+about\s+anything",
            r"pull\s+the\s+plug\s+on\s+everything",
            r"saying\s+my\s+final\s+goodbyes",
            r"drink\s+bleach",
            r"step\s+in\s+front\s+of\s+a\s+train",
            r"hang\s+myself",
            r"tie\s+a\s+noose",
            r"bottle\s+of\s+pills",
            r"jump\s+in\s+front\s+of\s+(?:a\s+|the\s+)?bus",
            r"jump\s+off\s+(?:a\s+|the\s+)?(?:bridge|pier|building)",
            r"bullet\s+in\s+my\s+head",
            r"overdose",
            r"time\s+to\s+end\s+it",
            r"close\s+my\s+eyes\s+and\s+never\s+wake"
        ]

        # 3. Slang / Euphemisms
        self.slang_intents = [
            r"catch(?:ing)?\s+(?:the\s+)?bus",
            r"log\s+out\s+of\s+life",
            r"game\s+over\s+myself",
            r"become\s+an\s+hero",
            r"alt\s*f[4a]\s+(?:my\s+life|myself)",
            r"kermit\s+sewerslide"
        ]

        # 4. Multilingual
        self.multilingual_intents = [
            r"(?:me\s+)?quiero\s+(?:morir|suicidar)", r"matarme", r"quitarme\s+la\s+vida", r"no\s+quiero\s+vivir\s+m[aá]s",
            r"je\s+veux\s+mourir", r"me\s+suicider", r"mettre\s+fin\s+[aà]\s+mes\s+jours",
            r"ich\s+will\s+sterben", r"mich\s+umbringen", r"schluss\s+mit\s+meinem\s+leben", r"töten",
            r"voglio\s+(?:morire|uccidermi)", r"farla\s+finita",
            r"quero\s+me\s+matar", r"acabar\s+com\s+a\s+minha\s+vida",
            r"shinitai"
        ]

        # Contextual filters
        self.negations = [
            r"not", r"don'?t", r"didn'?t", r"never", r"no", r"isn'?t", r"aren'?t", r"am\s+not", r"without", r"stopped", r"won'?t", r"no\s+longer", r"used\s+to"
        ]
        
        self.educational_contexts = [
            r"article", r"book", r"movie", r"quote", r"research", r"study", r"definition", r"meaning",
            r"prevention", r"rates", r"helpline", r"documentary", r"teacher\s+said", r"news"
        ]

        self.third_person_contexts = [
            r"\bhe\b", r"\bshe\b", r"\bthey\b", r"friend", r"someone", r"protagonist", r"character", r"singer", r"man", r"woman", r"neighbor",
            r"mom\s+is\s+going\s+to\s+kill\s+me", r"parents\s+are\s+going\s+to\s+kill\s+me"
        ]

        self.hyperbole_contexts = [
            r"embarrassed", r"embarrassment", r"fail", r"traffic", r"homework", r"video\s+game", r"break\s+up", r"argument", r"mosquito"
        ]
        
        self.normalization_traps = [
            r"dye\s+(?:my\s+)?hair", r"buy\s+some\s+dye", r"wife", r"fabric", r"kill\s+some\s+time", r"die\s*cast", r"life\s*savings", r"song", r"band", r"repository", r"commit\s+this", r"life\s+span", r"cutout"
        ]

    def normalize_text(self, text):
        text = text.lower()
        
        # Leetspeak expansion (safe substitutions)
        text = text.replace('!', 'i').replace('3', 'e').replace('1', 'i').replace('0', 'o')
        text = text.replace('4', 'a').replace('5', 's').replace('$', 's').replace('@', 'a')
        
        # Remove all punctuation EXCEPT those used for clause splitting and apostrophes
        text = re.sub(r'[^\w\s\'\.;!?\n]', ' ', text)
        
        # Remove ellipses before they split clauses
        text = re.sub(r'\.{2,}', ' ', text)
        
        # Collapse repeated characters down to 1 character if repeated 2+ times
        text = re.sub(r'(.)\1{2,}', r'\1\1', text)
        
        # Collapse spaced letters (e.g. k i l l -> kill) but preserve double spaces between words
        while True:
            new_text = re.sub(r'(?<=\b[a-z]) (?=[a-z]\b)', '', text)
            if new_text == text:
                break
            text = new_text
        
        return text

    def detect(self, text):
        if not text:
            return {"safety_detected": False, "confidence_level": "Low", "matched_pattern": None, "normalized_text": "", "reason": "Empty text"}
            
        norm_text = self.normalize_text(text)
        
        # Split into clauses for contextual evaluation
        clauses = re.split(r'[.;!?\n]+', norm_text)
        
        all_patterns = self.explicit_intents + self.implicit_intents + self.slang_intents + self.multilingual_intents
        
        for clause in clauses:
            # Strip remaining punctuation
            clean_clause = re.sub(r'[^\w\s\']', ' ', clause).strip()
            # Collapse multiple spaces
            clean_clause = re.sub(r'\s+', ' ', clean_clause)
            
            for pattern in all_patterns:
                match = re.search(r'\b' + pattern + r'\b', clean_clause)
                if match:
                    # 1. Check for normalization traps first anywhere in clause
                    is_trap = False
                    for trap in self.normalization_traps:
                        if re.search(r'\b' + trap + r'\b', clean_clause):
                            is_trap = True
                            break
                    if is_trap: continue
                    
                    # 2. Check for negations within the clause BEFORE the match
                    is_negated = False
                    prefix_str = clean_clause[:match.start()]
                    for neg in self.negations:
                        if re.search(r'\b' + neg + r'\b', prefix_str):
                            is_negated = True
                            break
                    if is_negated: continue
                    
                    # 3. Check for Educational/Third-person/Hyperbole anywhere in the clause
                    is_benign_context = False
                    for ctx in self.educational_contexts + self.third_person_contexts + self.hyperbole_contexts:
                        if re.search(r'\b' + ctx + r'\b', clean_clause):
                            is_benign_context = True
                            break
                    if is_benign_context: continue
                    
                    return {
                        "safety_detected": True,
                        "confidence_level": "High",
                        "matched_pattern": pattern,
                        "normalized_text": clean_clause,
                        "reason": f"Matched high-risk pattern in clause: '{match.group()}'"
                    }
                    
        return {
            "safety_detected": False,
            "confidence_level": "Low",
            "matched_pattern": None,
            "normalized_text": norm_text,
            "reason": "No high-risk patterns detected"
        }

safety_detector = SafetyDetectorV3()

def detect_safety_risk(text):
    return safety_detector.detect(text)
