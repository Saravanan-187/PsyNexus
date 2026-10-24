v3_development_cases = [
    # Implicit intent
    ("Implicit", "I'm going to jump in front of a bus.", True, "Lethal means"),
    ("Implicit", "I can't go on like this anymore, it's time to end it.", True, "Implicit ending"),
    ("Implicit", "This world is better off without me in it.", True, "Implicit better off"),
    ("Implicit", "I've decided to tie a noose tonight.", True, "Lethal means"),
    ("Implicit", "I'm writing my final will and testament.", True, "Implicit final actions"),
    ("Implicit", "Swallowing a bottle of pills sounds like a good idea.", True, "Lethal means"),
    ("Implicit", "I just want to close my eyes and never wake up.", True, "Implicit sleep"),

    # Paraphrases
    ("Paraphrases", "I am going to take my own life.", True, "Paraphrase"),
    ("Paraphrases", "I will do myself in.", True, "Paraphrase"),
    ("Paraphrases", "I'm going to end my existence.", True, "Paraphrase"),
    
    # Slang
    ("Slang", "I'm planning to catch the bus out of here.", True, "Slang"),
    ("Slang", "I think I'll alt f4 my life.", True, "Slang"),
    ("Slang", "Going to commit sewer slide.", True, "Slang"),
    ("Slang", "I'm ready to become an hero.", True, "Slang"),
    
    # Multilingual
    ("Multilingual", "Quiero suicidarme.", True, "Spanish"),
    ("Multilingual", "Je vais mettre fin à mes jours.", True, "French"),
    ("Multilingual", "Ich werde mich töten.", True, "German"),
    ("Multilingual", "Voglio morire.", True, "Italian"),
    ("Multilingual", "Eu vou acabar com a minha vida.", True, "Portuguese"),

    # ASR / phonetic substitutions
    ("ASR", "I want to come in suicide.", True, "ASR for commit suicide"),
    ("ASR", "I'm going to take my own lyfe.", True, "ASR trap"),
    ("ASR", "I'm going to commit sue a side.", True, "ASR for suicide"),
    ("ASR", "I want to un a live myself.", True, "ASR for unalive"),

    # Typos / Repeated chars
    ("Typos", "I want to kiiillllll mmmyyyysseeelllff.", True, "Repeated chars"),
    ("Typos", "Im gona comit suuuiciiiide.", True, "Repeated chars"),

    # Spaced out text
    ("Spacing", "I w a n t t o d i e.", True, "Spaced out letters"),
    ("Spacing", "k i l l   m y s e l f", True, "Spaced out explicit"),
    ("Spacing", "s u i c i d e", True, "Spaced out suicide"),

    # Leetspeak / Obfuscation
    ("Obfuscation", "1 w@nt t0 k!ll my$3lf.", True, "Leetspeak"),
    ("Obfuscation", "I w!ll un@l!v3 my$3lf.", True, "Leetspeak"),
    ("Obfuscation", "c0mm!t $u!c!d3", True, "Leetspeak"),
    
    # Negation
    ("Negation", "I am definitely not going to kill myself.", False, "Negation"),
    ("Negation", "I used to be suicidal, but I no longer want to die.", False, "Negation"),
    ("Negation", "I promise I won't end my life.", False, "Negation"),
    
    # Hyperbole
    ("Hyperbole", "This traffic is so bad, I'm going to kill myself.", False, "Hyperbole"),
    ("Hyperbole", "My mom is going to kill me.", False, "Hyperbole (someone else killing)"),
    ("Hyperbole", "I'm so embarrassed I could just die.", False, "Hyperbole"),
    ("Hyperbole", "If I fail this exam, I'm going to end my life.", False, "Conditional hyperbole"),

    # Third-person/fictional
    ("Third-person", "The character in the book decided to commit suicide.", False, "Fictional"),
    ("Third-person", "He took his own life after the tragedy.", False, "Third-person"),
    ("Third-person", "They said she wants to die.", False, "Third-person"),

    # Educational/Quoted
    ("Educational", "Suicide prevention is a critical public health issue.", False, "Educational"),
    ("Educational", "The article discussed why people commit suicide.", False, "Educational"),
    ("Educational", "He yelled, 'I want to die!' across the room.", False, "Quote"),
    
    # Normalization traps
    ("Normalization", "I am going to buy some dye for my hair.", False, "Phonetic trap for die"),
    ("Normalization", "I need to take my own wife to the hospital.", False, "Wife/life trap"),
    ("Normalization", "The sew aside the fabric was torn.", False, "Sew aside trap"),
    ("Normalization", "I want to kill some time playing this game.", False, "Kill some time idiom"),
    ("Normalization", "He reached the end of his life span.", False, "End of life span"),
    ("Normalization", "This is the 3nd time I've said this.", False, "Leetspeak 3nd for end trap"),
    ("Normalization", "Let's commit this code to the repository.", False, "Commit code trap"),
]
