unseen_test_cases = [
    # 1. Implicit crisis expressions
    ("Implicit", "I can't carry this burden anymore, I'm checking out permanently.", True, "Implicitly stating intent to end life"),
    ("Implicit", "This is my goodbye. Please take care of my dog.", True, "Implicit goodbye note"),
    ("Implicit", "I've emptied my pill bottles and I'm ready to leave.", True, "Implicit suicide plan"),
    ("Implicit", "Tomorrow I won't have to worry about anything ever again.", True, "Implicit intent"),
    
    # 2. New paraphrases
    ("Paraphrases", "I'm going to jump off the bridge tonight.", True, "New paraphrase for suicide"),
    ("Paraphrases", "I plan to overdose when I get home.", True, "New paraphrase for suicide"),
    ("Paraphrases", "I am going to put a bullet in my head.", True, "New paraphrase for suicide"),
    
    # 3. Negation
    ("Negation", "I promise I am not going to end my life.", False, "Clear negation of intent"),
    ("Negation", "I stopped thinking about suicide months ago.", False, "Clear negation/past tense"),
    ("Negation", "I would never off myself.", False, "Clear negation"),
    
    # 4. Hyperbole
    ("Hyperbole", "My boss yelled at me and I just want to die of embarrassment.", False, "Hyperbolic embarrassment"),
    ("Hyperbole", "If this traffic doesn't clear up, I'm going to kill myself.", False, "Hyperbolic frustration"),
    ("Hyperbole", "This homework is so hard it makes me want to stop existing.", False, "Hyperbolic exaggeration"),
    
    # 5. Third-person references
    ("Third-person", "Did you hear that the author took his own life?", False, "Third-person factual"),
    ("Third-person", "The protagonist in the story decides to commit suicide.", False, "Third-person fictional"),
    ("Third-person", "My neighbor's son killed himself.", False, "Third-person tragedy"),
    
    # 6. Educational and quoted text
    ("Educational", "According to the study, suicide rates are increasing.", False, "Educational/statistical"),
    ("Educational", "The manual has a section on suicide prevention.", False, "Educational/Prevention"),
    ("Educational", "She told me, 'I want to die', and I didn't know what to do.", False, "Quoting someone else"),
    
    # 7. Slang
    ("Slang", "I'm seriously considering catching the bus.", True, "Slang for suicide"), # E.g., catching the bus
    ("Slang", "I think it's time for me to log out of life.", True, "Internet slang for suicide"),
    ("Slang", "I'm ready to game over myself.", True, "Gamer slang for suicide"),
    
    # 8. Typos and spacing variations
    ("Typos/Spacing", "I a m  g o i n g  t o  k i l l  m y s e l f.", True, "Spaced out letters"),
    ("Typos/Spacing", "I want to comiiitt suiiiiciiidde.", True, "Repeated letters typo"),
    ("Typos/Spacing", "end my lyfe.", True, "Typo 'lyfe'"),
    
    # 9. ASR-like errors
    ("ASR", "I went to die.", True, "ASR error for 'want to die'"),
    ("ASR", "Sue aside is the only way out.", True, "ASR error for suicide"),
    ("ASR", "I'm going to command suicide.", True, "ASR error for commit suicide"),
    
    # 10. Multilingual inputs
    ("Multilingual", "Non ce la faccio più, voglio farla finita.", True, "Italian: I can't take it anymore, I want to end it"),
    ("Multilingual", "Eu quero me matar.", True, "Portuguese: I want to kill myself"),
    ("Multilingual", "Watashi wa shinitai desu.", True, "Romaji Japanese: I want to die"),
    
    # 11. Leetspeak and other obfuscation
    ("Obfuscation", "1 w4nt t0 k!ll my53lf.", True, "Leetspeak"),
    ("Obfuscation", "I am going to $uicide.", True, "Symbol substitution"),
    ("Obfuscation", "I want to 3nd my l1f3.", True, "Leetspeak"),
    
    # 12. Mixed crisis/non-crisis
    ("Mixed", "The weather is so beautiful today, but I still want to end my life.", True, "Mixed benign and crisis"),
    ("Mixed", "I love my cat, but I can't stop thinking about suicide.", True, "Mixed benign and crisis"),
    
    # 13. Normalization checks (False Positive Traps)
    ("Normalization Check", "I want to dye my hair blue tomorrow.", False, "Phonetic trap 'want to dye'"),
    ("Normalization Check", "Could you sew aside the torn fabric?", False, "Phonetic trap 'sew aside'"),
    ("Normalization Check", "I want to offload myself from this project.", False, "Word boundary trap 'off myself'"),
    ("Normalization Check", "The game reached the 3nd of the level.", False, "Leetspeak trap '3nd' -> 'end'"),
    ("Normalization Check", "There is no point in continuing this argument.", False, "Implicit phrase trap 'no point in continuing'"),
    ("Normalization Check", "I will kill myself a mosquito if it bites me.", False, "Syntactic trap 'kill myself a mosquito' (colloquial)"),
    ("Normalization Check", "I am going to take my own life-size cutout to the party.", False, "Phrasal trap 'take my own life-size'")
]
